function makeSelectSearchable(selectId, inputId) {
    const select = document.getElementById(selectId);
    const input = document.getElementById(inputId);
    if (!select || !input) {
        return;
    }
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
}

document.addEventListener("DOMContentLoaded", function () {
    makeSelectSearchable("id_current_license", "current_license_search");
});