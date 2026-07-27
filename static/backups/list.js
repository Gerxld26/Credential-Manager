document.querySelectorAll(".copy-path").forEach(function (button) {
    button.addEventListener("click", function () {
        navigator.clipboard.writeText(button.dataset.path);
        button.textContent = "Copiado";
        setTimeout(function () {
            button.innerHTML = '<i class="bi bi-clipboard"></i> Copiar ruta';
        }, 1500);
    });
});