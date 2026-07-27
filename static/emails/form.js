document.addEventListener("DOMContentLoaded", function () {
    const categoryField = document.getElementById("id_category");
    const emailTypeField = document.getElementById("id_email_type");
    const ownerGroup = document.querySelector(".field-owner");
    const areaGroup = document.querySelector(".field-area");
    const responsibleGroup = document.querySelector(".field-responsible");
    const popGroup = document.querySelectorAll(".field-pop");
    const exchangeGroup = document.querySelectorAll(".field-exchange");

    function toggleCategory() {
        const isPersonal = categoryField.value === "PERSONAL";
        ownerGroup.style.display = isPersonal ? "" : "none";
        areaGroup.style.display = isPersonal ? "none" : "";
        responsibleGroup.style.display = isPersonal ? "none" : "";
    }

    function toggleEmailType() {
        const isPop = emailTypeField.value === "POP";
        const isExchange = emailTypeField.value === "EXCHANGE_E1" || emailTypeField.value === "EXCHANGE_E3";
        popGroup.forEach(function (el) {
            el.style.display = isPop ? "" : "none";
        });
        exchangeGroup.forEach(function (el) {
            el.style.display = isExchange ? "" : "none";
        });
    }

    categoryField.addEventListener("change", toggleCategory);
    emailTypeField.addEventListener("change", toggleEmailType);
    toggleCategory();
    toggleEmailType();
});