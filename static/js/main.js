/* StudioFlow — Progressive enhancement JavaScript */
(function () {
    "use strict";

    // Subtle scrolled navbar state
    const navbar = document.getElementById("sfNavbar");
    if (navbar) {
        const updateNavbar = () => {
            if (window.scrollY > 24) {
                navbar.classList.add("is-scrolled");
            } else {
                navbar.classList.remove("is-scrolled");
            }
        };
        updateNavbar();
        window.addEventListener("scroll", updateNavbar, { passive: true });
    }

    // Auto-dismiss success/info alerts after 6 seconds while preserving manual close
    const alerts = document.querySelectorAll(".sf-alert.alert-success, .sf-alert.alert-info");
    alerts.forEach((alertEl) => {
        window.setTimeout(() => {
            if (window.bootstrap && alertEl.parentNode) {
                const instance = window.bootstrap.Alert.getOrCreateInstance(alertEl);
                instance.close();
            }
        }, 6000);
    });

    // Confirmation prompt for destructive/cancellation POST forms
    document.querySelectorAll("form[data-confirm]").forEach((form) => {
        form.addEventListener("submit", (event) => {
            const msg = form.getAttribute("data-confirm") || "Are you sure?";
            if (!window.confirm(msg)) {
                event.preventDefault();
            }
        });
    });

    // Dynamic service summary preview on the Appointment Request page
    const metaScript = document.getElementById("sf-service-meta");
    const serviceSelect = document.getElementById("id_service");
    const previewBody = document.getElementById("servicePreviewBody");

    if (metaScript && serviceSelect && previewBody) {
        let serviceMeta = {};
        try {
            serviceMeta = JSON.parse(metaScript.textContent);
        } catch (_err) {
            serviceMeta = {};
        }

        const renderPreview = () => {
            const selectedId = serviceSelect.value;
            const info = serviceMeta[selectedId];
            if (!info) {
                previewBody.innerHTML =
                    "Select a service to preview its estimated duration and starting price.";
                return;
            }

            previewBody.textContent = "";

            const cat = document.createElement("div");
            cat.className = "small text-sf-gold fw-semibold text-uppercase mb-1";
            cat.textContent = info.category;

            const name = document.createElement("div");
            name.className = "h5 sf-serif text-dark mb-2";
            name.textContent = info.name;

            const metaRow = document.createElement("div");
            metaRow.className = "d-flex justify-content-between align-items-center pt-2 border-top";

            const duration = document.createElement("span");
            duration.className = "small text-muted";
            duration.textContent = "Est. " + info.duration;

            const price = document.createElement("span");
            price.className = "h5 sf-serif text-dark mb-0";
            price.textContent = "$" + info.price;

            metaRow.appendChild(duration);
            metaRow.appendChild(price);
            previewBody.appendChild(cat);
            previewBody.appendChild(name);
            previewBody.appendChild(metaRow);
        };

        serviceSelect.addEventListener("change", renderPreview);
        renderPreview();
    }
})();
