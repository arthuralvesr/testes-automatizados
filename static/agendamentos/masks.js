function onlyDigits(value) {
    return value.replace(/\D/g, "");
}

function maskCpf(value) {
    const digits = onlyDigits(value).slice(0, 11);
    return digits
        .replace(/(\d{3})(\d)/, "$1.$2")
        .replace(/(\d{3})(\d)/, "$1.$2")
        .replace(/(\d{3})(\d{1,2})$/, "$1-$2");
}

function maskTelefone(value) {
    const digits = onlyDigits(value).slice(0, 11);

    if (digits.length <= 10) {
        return digits
            .replace(/(\d{2})(\d)/, "($1) $2")
            .replace(/(\d{4})(\d)/, "$1-$2");
    }

    return digits
        .replace(/(\d{2})(\d)/, "($1) $2")
        .replace(/(\d{5})(\d)/, "$1-$2");
}

function maskCrm(value) {
    const cleaned = value.toUpperCase().replace(/[^A-Z0-9]/g, "").slice(0, 9);
    const match = cleaned.match(/^([A-Z]{0,3})(\d{0,6})$/);

    if (!match) {
        return cleaned;
    }

    const prefix = match[1];
    const numbers = match[2];
    return [prefix, numbers].filter(Boolean).join(" ");
}

const masks = {
    cpf: maskCpf,
    telefone: maskTelefone,
    crm: maskCrm,
};

document.querySelectorAll("[data-mask]").forEach((input) => {
    const applyMask = masks[input.dataset.mask];

    if (!applyMask) {
        return;
    }

    input.value = applyMask(input.value);
    input.addEventListener("input", () => {
        input.value = applyMask(input.value);
    });
});
