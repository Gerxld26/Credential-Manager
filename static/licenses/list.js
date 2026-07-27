function getCsrfToken() {
    const match = document.cookie.match(/csrftoken=([^;]+)/);
    return match ? match[1] : "";
}

document.querySelectorAll(".copy-email").forEach(function (button) {
    const original = button.innerHTML;
    button.addEventListener("click", function () {
        navigator.clipboard.writeText(button.dataset.email);
        button.textContent = "Copiado";
        setTimeout(function () {
            button.innerHTML = original;
        }, 1500);
    });
});

document.querySelectorAll(".reveal-password").forEach(function (button) {
    const original = button.innerHTML;
    button.addEventListener("click", function () {
        fetch(button.dataset.url, {
            method: "POST",
            headers: {
                "X-CSRFToken": getCsrfToken(),
            },
        })
            .then(function (response) {
                if (!response.ok) {
                    throw new Error("No autorizado");
                }
                return response.json();
            })
            .then(function (data) {
                navigator.clipboard.writeText(data.password);
                button.textContent = "Copiado";
                setTimeout(function () {
                    button.innerHTML = original;
                }, 1500);
            })
            .catch(function () {
                alert("No tiene permiso para ver esta contrasena.");
            });
    });
});