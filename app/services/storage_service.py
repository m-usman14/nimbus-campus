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
        from azure.storage.blob import (
            BlobSasPermissions,
            BlobServiceClient,
            generate_blob_sas,
        )

        blob_service = BlobServiceClient.from_connection_string(connection_string)
        container = blob_service.get_container_client(container_name)
        try:
            container.create_container()
        except Exception:
            pass
        container.upload_blob(name=blob_name, data=file_stream, overwrite=True)

        account_name = blob_service.account_name
        account_key = None
        for setting in connection_string.split(";"):
            if setting.startswith("AccountKey="):
                account_key = setting.split("=", 1)[1]
                break
        if account_name and account_key:
            sas_token = generate_blob_sas(
                account_name=account_name,
                container_name=container_name,
                blob_name=blob_name,
                account_key=account_key,
                permission=BlobSasPermissions(read=True),
                expiry=datetime.now(timezone.utc) + timedelta(days=7),
            )
            return f"{container.url}/{blob_name}?{sas_token}"
        return f"{container.url}/{blob_name}"

    upload_dir = os.path.join(os.getcwd(), "app", "static", "uploads")
    os.makedirs(upload_dir, exist_ok=True)
    local_path = os.path.join(upload_dir, blob_name.replace("resources/", ""))
    with open(local_path, "wb") as output:
        output.write(file_stream.read())
    return f"/static/uploads/{os.path.basename(local_path)}"
