import os
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import PurePosixPath


class StorageError(ValueError):
    pass


def allowed_image(filename):
    return PurePosixPath(filename).suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}


def upload_resource_image(file_stream, filename, content_type=None):
    if not allowed_image(filename):
        raise StorageError("Only JPG, PNG, and WebP images are allowed.")

    extension = PurePosixPath(filename).suffix.lower()
    blob_name = f"resources/{uuid.uuid4().hex}{extension}"
    connection_string = os.getenv("AZURE_STORAGE_CONNECTION_STRING")
    container_name = os.getenv("AZURE_STORAGE_CONTAINER", "nimbus-resources")

    if connection_string:
        from azure.storage.blob import BlobServiceClient

        blob_service = BlobServiceClient.from_connection_string(connection_string)
        container = blob_service.get_container_client(container_name)
        try:
            container.create_container()
        except Exception:
            pass
        container.upload_blob(name=blob_name, data=file_stream, overwrite=True)

        return f"{container.url}/{blob_name}"

    upload_dir = os.path.join(os.getcwd(), "app", "static", "uploads")
    os.makedirs(upload_dir, exist_ok=True)
    local_path = os.path.join(upload_dir, blob_name.replace("resources/", ""))
    with open(local_path, "wb") as output:
        output.write(file_stream.read())
    return f"/static/uploads/{os.path.basename(local_path)}"


def _parse_connection_string(connection_string):
    parts = {}
    for setting in connection_string.split(";"):
        if "=" in setting:
            key, value = setting.split("=", 1)
            parts[key] = value
    return parts


def signed_image_url(url, hours=1):
    """Return a short-lived read-only SAS URL for a private blob.

    The database keeps the plain blob URL and a fresh SAS token is added each
    time a page is rendered, so image links never expire in the database.
    Local uploads and external URLs are returned unchanged.
    """
    connection_string = os.getenv("AZURE_STORAGE_CONNECTION_STRING")
    if not url or not connection_string:
        return url
    settings = _parse_connection_string(connection_string)
    account_name = settings.get("AccountName")
    account_key = settings.get("AccountKey")
    container_name = os.getenv("AZURE_STORAGE_CONTAINER", "nimbus-resources")
    if not account_name or not account_key:
        return url
    plain_url = url.split("?", 1)[0]
    marker = f"/{container_name}/"
    if f"{account_name}.blob." not in plain_url or marker not in plain_url:
        return url
    blob_name = plain_url.split(marker, 1)[1]
    from azure.storage.blob import BlobSasPermissions, generate_blob_sas
    sas_token = generate_blob_sas(
        account_name=account_name,
        container_name=container_name,
        blob_name=blob_name,
        account_key=account_key,
        permission=BlobSasPermissions(read=True),
        expiry=datetime.now(timezone.utc) + timedelta(hours=hours),
    )
    return f"{plain_url}?{sas_token}"
