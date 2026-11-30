const btn = document.getElementById("theme-toggle");
const html = document.documentElement;

// восстановить сохранённую тему
if (localStorage.getItem("theme") === "light") {
    html.setAttribute("data-theme", "light");
    btn.textContent = "Тёмная тема";
}

btn.addEventListener("click", () => {
    if (html.getAttribute("data-theme") === "light") {
        html.removeAttribute("data-theme");
        localStorage.setItem("theme", "dark");
        btn.textContent = "Светлая тема";
    } else {
        html.setAttribute("data-theme", "light");
        localStorage.setItem("theme", "light");
        btn.textContent = "Тёмная тема";
    }
});