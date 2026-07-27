document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll("select.searchable-select").forEach(function (select) {
        if (select.dataset.searchableReady === "true") {
            return;
        }
        select.dataset.searchableReady = "true";

        const input = document.createElement("input");
        input.type = "text";
        input.className = "form-control form-control-sm mb-1";
        input.placeholder = "Buscar...";
        select.parentNode.insertBefore(input, select);

        input.addEventListener("input", function () {
            const term = input.value.trim().toLowerCase();
            Array.from(select.options).forEach(function (option) {
                if (!option.value) {
                    option.hidden = false;
                    return;
                }
                option.hidden = term.length > 0 && !option.text.toLowerCase().includes(term);
            });
        });
    });
});