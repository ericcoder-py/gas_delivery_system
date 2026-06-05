document.addEventListener("DOMContentLoaded", () => {
    const isAuthenticated = document.body.dataset.authenticated === "true";
    const bell = document.getElementById("notificationBell");

    if (!isAuthenticated) {
        return;
    }

    const fetchNotifications = async () => {
        try {
            const response = await fetch("/api/notifications");
            if (!response.ok) return;
            const notifications = await response.json();
            notifications.forEach((notification) => {
                showNotification(notification);
                markNotificationRead(notification.id);
            });
        } catch (error) {
            console.debug("Notification fetch failed", error);
        }
    };

    if (bell) {
        bell.addEventListener("click", fetchNotifications);
    }

    fetchNotifications();
    window.setInterval(fetchNotifications, 15000);
});

function showNotification(notification) {
    const container = document.getElementById("notificationToastContainer");
    if (!container || typeof bootstrap === "undefined") return;

    const toastElement = document.createElement("div");
    toastElement.className = "toast";
    toastElement.setAttribute("role", "status");
    toastElement.setAttribute("aria-live", "polite");
    toastElement.setAttribute("aria-atomic", "true");
    toastElement.innerHTML = `
        <div class="toast-header">
            <strong class="me-auto">GasConnect</strong>
            <small>Now</small>
            <button type="button" class="btn-close" data-bs-dismiss="toast" aria-label="Close"></button>
        </div>
        <div class="toast-body">${escapeHtml(notification.message)}</div>
    `;
    container.appendChild(toastElement);
    const toast = new bootstrap.Toast(toastElement, { delay: 6000 });
    toastElement.addEventListener("hidden.bs.toast", () => toastElement.remove());
    toast.show();
}

function markNotificationRead(id) {
    fetch(`/api/notifications/${id}/read`, { method: "POST" }).catch(() => {});
}

function escapeHtml(value) {
    return String(value)
        .replaceAll("&", "&amp;")
        .replaceAll("<", "&lt;")
        .replaceAll(">", "&gt;")
        .replaceAll('"', "&quot;")
        .replaceAll("'", "&#039;");
}
