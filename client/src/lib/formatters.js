export function formatCurrency(value, currency = "USD") {
    if (value === null || value === undefined) {
        return "—"
    }

    return new Intl.NumberFormat("en-US", {
        style: "currency",
        currency,
        minimumFractionDigits: 0,
        maximumFractionDigits: 2,
    }).format(Number(value))
}

export function formatNumber(value) {
    return new Intl.NumberFormat("en-US").format(value)
}

export function formatPercentage(value) {
    return new Intl.NumberFormat("en-US", {
        style: "percent",
        maximumFractionDigits: 2,
    }).format(value)
}

export function formatLabel(value) {
    if (!value) return "—"

    const labels = {
        youtube: "YouTube",
        instagram: "Instagram",
        tiktok: "TikTok",
    }

    if (labels[value]) return labels[value]

    return value
        .split("_")
        .map(
            (word) =>
                word.charAt(0).toUpperCase() + word.slice(1)
        )
        .join(" ")
}

export function formatDate(value) {
    if (!value) return "—"

    const date = /^\d{4}-\d{2}-\d{2}$/.test(value)
        ? new Date(`${value}T00:00:00`)
        : new Date(value)

    return new Intl.DateTimeFormat("en-US", {
        month: "short",
        day: "numeric",
        year: "numeric",
    }).format(date)
}