document.addEventListener("DOMContentLoaded", () => {
    // ---------- Смена темы ----------
    const themeToggleBtn = document.getElementById("theme-toggle");
    const htmlElement = document.documentElement;

    if (themeToggleBtn) {
        if (localStorage.getItem("theme") === "light") {
            htmlElement.setAttribute("data-theme", "light");
            themeToggleBtn.textContent = "Тёмная тема";
        }

        themeToggleBtn.addEventListener("click", () => {
            if (htmlElement.getAttribute("data-theme") === "light") {
                htmlElement.removeAttribute("data-theme");
                localStorage.setItem("theme", "dark");
                themeToggleBtn.textContent = "Светлая тема";
            } else {
                htmlElement.setAttribute("data-theme", "light");
                localStorage.setItem("theme", "light");
                themeToggleBtn.textContent = "Тёмная тема";
            }
        });
    }

    // ---------- Дропдаун "Добавить" ----------
    const addBtn = document.getElementById("add-menu-btn");
    const addDropdown = document.getElementById("add-dropdown");

    if (addBtn && addDropdown) {
        addBtn.addEventListener("click", (e) => {
            e.stopPropagation();
            addDropdown.classList.toggle("open");
        });

        document.addEventListener("click", () => {
            addDropdown.classList.remove("open");
        });

        addDropdown.querySelectorAll(".add-dropdown-item").forEach(item => {
            item.addEventListener("click", () => addDropdown.classList.remove("open"));
        });
    }
});