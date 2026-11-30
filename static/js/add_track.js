document.addEventListener("DOMContentLoaded", () => {

    // ---------- Превью обложки ----------
    const imageInput = document.getElementById("image-input");
    const imagePreview = document.getElementById("image-preview");
    const uploadLabel = document.getElementById("upload-label");

    imageInput.addEventListener("change", () => {
        const file = imageInput.files[0];

        if (file) {
            const reader = new FileReader();
            reader.onload = (e) => {
                imagePreview.src = e.target.result;
                imagePreview.style.display = "block";
                uploadLabel.innerHTML = `Выбран файл: <span>${file.name}</span>`;
            };
            reader.readAsDataURL(file);
        } else {
            imagePreview.style.display = "none";
            uploadLabel.innerHTML =
                'Нажмите или перетащите файл сюда <span>(JPG, PNG, WEBP)</span>';
        }
    });

    // ---------- Продолжительность: только цифры и ":" ----------
    const durationInput = document.getElementById("duration");
    durationInput.addEventListener("input", () => {
        // оставляем только цифры и ":"
        let v = durationInput.value.replace(/[^0-9:]/g, "");

        // максимум одно двоеточие
        const parts = v.split(":");
        if (parts.length > 2) {
            v = parts[0] + ":" + parts.slice(1).join("");
        }

        // в каждой части максимум 2 цифры, значение не больше 59
        const p = v.split(":");
        if (p[0]) {
            p[0] = p[0].slice(0, 2);
            if (parseInt(p[0], 10) > 59) p[0] = "59";
        }
        if (p[1]) {
            p[1] = p[1].slice(0, 2);
            if (parseInt(p[1], 10) > 59) p[1] = "59";
        }

        durationInput.value = p.join(":");
    });

    // ---------- Год: только цифры ----------
    const yearInput = document.getElementById("year");
    yearInput.addEventListener("input", () => {
        yearInput.value = yearInput.value.replace(/[^0-9]/g, "").slice(0, 4);
    });
});