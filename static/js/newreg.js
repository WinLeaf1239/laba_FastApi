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
