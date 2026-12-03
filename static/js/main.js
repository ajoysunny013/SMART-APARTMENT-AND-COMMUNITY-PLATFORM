document.addEventListener("DOMContentLoaded", function () {
    // Enable Bootstrap client-side validation on forms with .needs-validation
    const forms = document.querySelectorAll(".needs-validation");
    Array.from(forms).forEach(function (form) {
        form.addEventListener(
            "submit",
            function (event) {
                if (!form.checkValidity()) {
                    event.preventDefault();
                    event.stopPropagation();
                }
                form.classList.add("was-validated");
            },
            false
        );
    });

    // Auto-dismiss non-error alerts after 5 seconds
    const alerts = document.querySelectorAll(".alert.auto-dismiss");
    alerts.forEach(function (alertEl) {
        setTimeout(function () {
            if (window.bootstrap && bootstrap.Alert) {
                const instance = bootstrap.Alert.getOrCreateInstance(alertEl);
                instance.close();
            }
        }, 5000);
    });
});
