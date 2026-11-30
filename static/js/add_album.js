    // ---------- Превью обложки альбома ----------
    const imageInput = document.getElementById("image-input");
    const imagePreview = document.getElementById("image-preview");
    const uploadLabel = document.getElementById("upload-label");

    if (imageInput) {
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
                uploadLabel.innerHTML = 'Нажмите или перетащите файл сюда <span>(JPG, PNG, WEBP)</span>';
            }
        });
    }

document.addEventListener("DOMContentLoaded", () => {

    const tracksList = document.getElementById("tracks-list");
    const addBtn = document.getElementById("add-track-btn");
    const tracksData = document.getElementById("tracks-data");
    const form = tracksList.closest("form");

    // создаёт одну строку: [название] [MM:SS] [×]
    function createRow() {
        const row = document.createElement("div");
        row.className = "track-row";

        const nameIn = document.createElement("input");
        nameIn.type = "text";
        nameIn.className = "track-name";
        nameIn.placeholder = "Название трека";

        const durIn = document.createElement("input");
        durIn.type = "text";
        durIn.className = "track-duration";
        durIn.placeholder = "3:45";
        durIn.setAttribute("inputmode", "numeric");
        durIn.setAttribute("maxlength", "5");
        durIn.setAttribute("pattern", "^[0-5]?[0-9]:[0-5][0-9]$");
        durIn.title = "Формат: MM:SS, от 00:00 до 59:59";

        // фильтр: только цифры и одно двоеточие, минимум/максимум 00–59
        durIn.addEventListener("input", () => {
            let v = durIn.value.replace(/[^0-9:]/g, "");

            const parts = v.split(":");
            if (parts.length > 2) {
                v = parts[0] + ":" + parts.slice(1).join("");
            }

            const p = v.split(":");
            if (p[0]) {
                p[0] = p[0].slice(0, 2);
                if (parseInt(p[0], 10) > 59) p[0] = "59";
            }
            if (p[1]) {
                p[1] = p[1].slice(0, 2);
                if (parseInt(p[1], 10) > 59) p[1] = "59";
            }

            durIn.value = p.join(":");
            durIn.setCustomValidity("");
        });

        const rm = document.createElement("button");
        rm.type = "button";
        rm.className = "remove-track-btn";
        rm.title = "Удалить трек";
        rm.textContent = "×";
        rm.addEventListener("click", () => row.remove());

        row.append(nameIn, durIn, rm);
        tracksList.appendChild(row);
        return row;
    }

    // стартовая пустая строка
    createRow();

    addBtn.addEventListener("click", () => {
        const row = createRow();
        row.querySelector(".track-name").focus();
    });

    // при отправке собираем JSON со всеми непустыми треками
    form.addEventListener("submit", () => {
        const rows = tracksList.querySelectorAll(".track-row");
        const tracks = [];
        rows.forEach(row => {
            const name = row.querySelector(".track-name").value.trim();
            const duration = row.querySelector(".track-duration").value.trim();
            if (name || duration) {
                tracks.push({ name, duration });
            }
        });
        tracksData.value = JSON.stringify(tracks);
    });

    // ---------- Год: только цифры, 0000–2027 ----------
    const yearInput = document.getElementById("year");
    yearInput.addEventListener("input", () => {
        yearInput.value = yearInput.value.replace(/[^0-9]/g, "").slice(0, 4);

        if (yearInput.value && parseInt(yearInput.value, 10) > 2027) {
            yearInput.setCustomValidity("Год должен быть от 0000 до 2027");
        } else {
            yearInput.setCustomValidity("");
        }
    });
});