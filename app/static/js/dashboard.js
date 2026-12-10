const menuButton = document.getElementById("menuButton");
const sidebar = document.getElementById("dashboardSidebar");

if (menuButton && sidebar) {
    menuButton.addEventListener("click", () => {
        const isOpen = sidebar.classList.toggle("open");
        menuButton.setAttribute("aria-expanded", String(isOpen));
    });
}
