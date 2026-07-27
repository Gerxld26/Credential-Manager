document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll(".area-toggle").forEach(function (button) {
        button.addEventListener("click", function () {
            var areaId = button.getAttribute("data-area-id");
            var expanded = button.getAttribute("aria-expanded") === "true";
            var rows = document.querySelectorAll('tr[data-parent-id="' + areaId + '"]');

            rows.forEach(function (row) {
                if (expanded) {
                    row.style.opacity = "0";
                    window.setTimeout(function () {
                        row.style.display = "none";
                    }, 150);
                } else {
                    row.style.display = "";
                    row.style.opacity = "0";
                    window.requestAnimationFrame(function () {
                        row.style.opacity = "1";
                    });
                }
            });

            button.setAttribute("aria-expanded", String(!expanded));
            var icon = button.querySelector("i");
            if (icon) {
                icon.classList.toggle("bi-chevron-right", expanded);
                icon.classList.toggle("bi-chevron-down", !expanded);
            }
        });
    });
});