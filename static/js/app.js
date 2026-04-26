const prefersReducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

const updateRangeOutputs = () => {
    document.querySelectorAll("[data-range-id]").forEach((input) => {
        const output = document.querySelector(`[data-range-output="${input.dataset.rangeId}"]`);
        if (!output) {
            return;
        }

        const sync = () => {
            if (input.name === "temperature_c") {
                output.textContent = `${Number(input.value).toFixed(1)} C`;
            } else if (input.name === "duration_hours") {
                output.textContent = `${input.value} jam`;
            } else {
                output.textContent = `${input.value}/10`;
            }
        };

        sync();
        input.addEventListener("input", sync);
    });
};

const wireMorphSurfaces = () => {
    const selectors = [
        ".site-header",
        ".page-intro",
        ".glass-card",
        ".feature-card",
        ".dashboard-card",
        ".metric-card",
        ".status-banner",
        ".alert-box",
        ".note-box",
        ".empty-state",
        ".diagnosis-card",
        ".rule-card",
        ".insight-card",
        ".choice-chip",
        ".button",
        ".stack-link",
    ];

    document.querySelectorAll(selectors.join(",")).forEach((surface) => {
        const syncPointer = (event) => {
            const rect = surface.getBoundingClientRect();
            const x = event.clientX - rect.left;
            const y = event.clientY - rect.top;
            surface.style.setProperty("--pointer-x", `${x}px`);
            surface.style.setProperty("--pointer-y", `${y}px`);
        };

        surface.addEventListener("pointermove", syncPointer);
        surface.addEventListener("pointerenter", syncPointer);
    });
};

const animateGauge = () => {
    document.querySelectorAll(".severity-gauge[data-score]").forEach((gauge) => {
        const target = Number(gauge.dataset.score || 0);
        const label = gauge.querySelector("[data-score-text]");

        if (prefersReducedMotion || !label) {
            label.textContent = target.toFixed(1);
            return;
        }

        let current = 0;
        const duration = 800;
        const start = performance.now();

        const step = (timestamp) => {
            const elapsed = timestamp - start;
            const progress = Math.min(elapsed / duration, 1);
            current = target * (1 - Math.pow(1 - progress, 3));
            label.textContent = current.toFixed(1);

            if (progress < 1) {
                window.requestAnimationFrame(step);
            }
        };

        window.requestAnimationFrame(step);
    });
};

const revealOnScroll = () => {
    const revealTargets = document.querySelectorAll("[data-reveal]");
    if (!revealTargets.length) {
        return;
    }

    if (prefersReducedMotion) {
        revealTargets.forEach((item) => item.classList.add("in-view"));
        return;
    }

    const observer = new IntersectionObserver(
        (entries) => {
            entries.forEach((entry) => {
                if (entry.isIntersecting) {
                    entry.target.classList.add("in-view");
                    observer.unobserve(entry.target);
                }
            });
        },
        {
            threshold: 0.12,
        }
    );

    revealTargets.forEach((item) => observer.observe(item));
};

const wireChoiceChips = () => {
    document.querySelectorAll(".choice-chip input[type='checkbox']").forEach((input) => {
        const chip = input.closest(".choice-chip");
        if (!chip) {
            return;
        }

        const sync = () => {
            chip.classList.toggle("is-checked", input.checked);
        };

        sync();
        input.addEventListener("change", sync);
    });
};

const wirePageTransitions = () => {
    const delay = 180;

    document.querySelectorAll('a[href^="/"]').forEach((link) => {
        link.addEventListener("click", (event) => {
            if (
                event.metaKey ||
                event.ctrlKey ||
                event.shiftKey ||
                event.altKey ||
                link.target === "_blank"
            ) {
                return;
            }

            const currentUrl = new URL(window.location.href);
            const nextUrl = new URL(link.href, window.location.origin);
            if (currentUrl.pathname === nextUrl.pathname && currentUrl.search === nextUrl.search) {
                return;
            }

            event.preventDefault();
            document.body.classList.add("is-leaving");
            window.setTimeout(() => {
                window.location.href = link.href;
            }, delay);
        });
    });

    document.querySelectorAll("[data-animate-form]").forEach((form) => {
        form.addEventListener("submit", () => {
            const submitButton = form.querySelector('button[type="submit"]');
            if (submitButton) {
                submitButton.disabled = true;
                submitButton.textContent = "Memproses...";
            }
            if (!prefersReducedMotion) {
                document.body.classList.add("is-leaving");
            }
        });
    });
};

const focusResultPanel = () => {
    const resultAnchor = document.querySelector("[data-result-anchor]");
    const hasComputedResult =
        document.querySelector(".status-banner") ||
        document.querySelector(".gauge-shell");

    if (!resultAnchor || !hasComputedResult) {
        return;
    }

    if (prefersReducedMotion) {
        resultAnchor.scrollIntoView({ block: "start" });
        return;
    }

    window.setTimeout(() => {
        resultAnchor.scrollIntoView({ behavior: "smooth", block: "start" });
    }, 160);
};

document.addEventListener("DOMContentLoaded", () => {
    document.body.classList.add("is-ready");
    updateRangeOutputs();
    wireMorphSurfaces();
    animateGauge();
    revealOnScroll();
    wireChoiceChips();
    wirePageTransitions();
    focusResultPanel();
});
