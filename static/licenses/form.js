document.addEventListener("DOMContentLoaded", function () {
    const input = document.getElementById("host_search");
    if (!input) {
        return;
    }
    input.addEventListener("input", function () {
        const term = input.value.trim().toLowerCase();
        document.querySelectorAll("#host_checklist .host-check-row").forEach(function (row) {
            const label = row.querySelector("label").textContent.toLowerCase();
            row.style.display = term.length > 0 && !label.includes(term) ? "none" : "";
        });
    });
});