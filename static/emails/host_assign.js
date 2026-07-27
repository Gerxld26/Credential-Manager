document.addEventListener("DOMContentLoaded", function () {
    const searchInput = document.getElementById("email_host_search");
    const areaSelect = document.getElementById("email_host_area_filter");
    const rows = document.querySelectorAll("#email_host_checklist .email-host-check-row");

    if (!searchInput || rows.length === 0) {
        return;
    }

    function applyFilters() {
        const term = searchInput.value.trim().toLowerCase();
        const areaId = areaSelect ? areaSelect.value : "";

        rows.forEach(function (row) {
            const label = row.querySelector("label").textContent.toLowerCase();
            const matchesText = term.length === 0 || label.includes(term);
            const matchesArea = areaId === "" || row.dataset.areaId === areaId;
            row.style.display = matchesText && matchesArea ? "" : "none";
        });
    }

    searchInput.addEventListener("input", applyFilters);
    if (areaSelect) {
        areaSelect.addEventListener("change", applyFilters);
    }
});