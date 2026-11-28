document.addEventListener("DOMContentLoaded", () => {
    const themeToggleBtn = document.getElementById("theme-toggle");
    const htmlElement = document.documentElement;

    // Проверяем, сохранял ли пользователь тему ранее
    const savedTheme = localStorage.getItem("theme");
    if (savedTheme === "light") {
        htmlElement.setAttribute("data-theme", "light");
        themeToggleBtn.textContent = "Тёмная тема";
    }

    // Обработчик нажатия на кнопку
    themeToggleBtn.addEventListener("click", () => {
        const currentTheme = htmlElement.getAttribute("data-theme");

        if (currentTheme === "light") {
            htmlElement.removeAttribute("data-theme");
            localStorage.setItem("theme", "dark");
            themeToggleBtn.textContent = "Светлая тема";
        } else {
            htmlElement.setAttribute("data-theme", "light");
            localStorage.setItem("theme", "light");
            themeToggleBtn.textContent = "Тёмная тема";
        }
    });
});

const addBtn = document.getElementById("add-menu-btn");
const addDropdown = document.getElementById("add-dropdown");

if (addBtn && addDropdown) {
    addBtn.addEventListener("click", (e) => {
        e.stopPropagation();
        addDropdown.classList.toggle("open");
    });

    // клик вне меню — закрываем
    document.addEventListener("click", () => {
        addDropdown.classList.remove("open");
    });

    // клик по пункту меню — закрываем (переход произойдёт по href)
    addDropdown.querySelectorAll(".add-dropdown-item").forEach(item => {
        item.addEventListener("click", () => addDropdown.classList.remove("open"));
    });
}