document.addEventListener("DOMContentLoaded", () => {
    // 1. Показ / скрытие для всех полей с кнопкой-глазиком (пароль и код админа)
    const eyeButtons = document.querySelectorAll(".eye-btn");

    eyeButtons.forEach((btn) => {
        btn.addEventListener("click", () => {
            const targetId = btn.getAttribute("data-target");
            const input = document.getElementById(targetId);

            if (input) {
                const isPassword = input.type === "password";
                input.type = isPassword ? "text" : "password";
                btn.style.color = isPassword ? "var(--accent)" : "";
            }
        });
    });

    // 2. Превью аватарки вместо кнопки выбора
    const avatarInput = document.getElementById("avatar-input");
    const uploadBtn = document.getElementById("avatar-upload-btn");
    const previewBox = document.getElementById("avatar-preview-box");
    const previewImg = document.getElementById("avatar-preview-img");

    avatarInput.addEventListener("change", (event) => {
        const file = event.target.files[0];
        if (file) {
            const reader = new FileReader();
            reader.onload = (e) => {
                previewImg.src = e.target.result;
                uploadBtn.classList.add("hidden");
                previewBox.classList.remove("hidden");
            };
            reader.readAsDataURL(file);
        }
    });
});
