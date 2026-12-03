document.addEventListener("DOMContentLoaded", function () {
    // 1. Bootstrap client-side validation on forms with .needs-validation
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

    // 2. Auto-dismiss non-error alerts after 5 seconds
    const alerts = document.querySelectorAll(".alert.auto-dismiss");
    alerts.forEach(function (alertEl) {
        setTimeout(function () {
            if (window.bootstrap && bootstrap.Alert) {
                const instance = bootstrap.Alert.getOrCreateInstance(alertEl);
                instance.close();
            }
        }, 5000);
    });

    // 3. Smooth KPI count-up animation for dashboard numbers
    const counters = document.querySelectorAll("[data-countup]");
    counters.forEach(function (el) {
        const target = parseInt(el.getAttribute("data-countup"), 10);
        if (isNaN(target) || target <= 0) return;

        const duration = 550;
        const startTime = performance.now();

        function tick(now) {
            const elapsed = now - startTime;
            const progress = Math.min(elapsed / duration, 1);
            const eased = 1 - Math.pow(1 - progress, 3);
            el.textContent = Math.round(eased * target);
            if (progress < 1) {
                requestAnimationFrame(tick);
            } else {
                el.textContent = target;
            }
        }
        requestAnimationFrame(tick);
    });

    // 4. Instant client-side quick filter for tables with [data-quick-filter]
    const quickInputs = document.querySelectorAll("[data-quick-filter]");
    quickInputs.forEach(function (input) {
        const targetSelector = input.getAttribute("data-quick-filter");
        const rows = document.querySelectorAll(targetSelector);
        input.addEventListener("input", function () {
            const term = input.value.trim().toLowerCase();
            rows.forEach(function (row) {
                const text = row.textContent.toLowerCase();
                row.style.display = text.includes(term) ? "" : "none";
            });
        });
    });
});
