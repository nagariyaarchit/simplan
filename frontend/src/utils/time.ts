export function formatDuration(minutes: number): string {
    const hours = Math.floor(minutes / 60);
    const remaining = minutes % 60;

    if (hours === 0) {
        return `${remaining}m`;
    }

    if (remaining === 0) {
        return `${hours}h`;
    }

    return `${hours}h ${remaining}m`;
}

export function formatDate(date: string): string {
    return new Date(`${date}T00:00:00`).toLocaleDateString(
        "en-CA",
        {
            weekday: "long",
            month: "long",
            day: "numeric",
        }
    );
}
