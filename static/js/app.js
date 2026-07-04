// MedConnect client-side script
(function () {
    "use strict";

    // Auto-dismiss flash messages with a smooth fade
    document.querySelectorAll(".flash").forEach(function (el) {
        var closeBtn = document.createElement("button");
        closeBtn.setAttribute("aria-label", "Dismiss");
        closeBtn.style.cssText = "margin-left:auto;background:transparent;border:0;cursor:pointer;font-size:1rem;color:inherit;opacity:.6;padding:0 0 0 .5rem;";
        closeBtn.textContent = "×";
        closeBtn.addEventListener("click", function () {
            el.style.transition = "opacity .25s, transform .25s";
            el.style.opacity = "0";
            el.style.transform = "translateY(-4px)";
            setTimeout(function () { el.remove(); }, 260);
        });
        el.style.display = "flex";
        el.style.alignItems = "center";
        el.appendChild(closeBtn);

        setTimeout(function () {
            el.style.transition = "opacity .5s";
            el.style.opacity = "0";
            setTimeout(function () { el.remove(); }, 520);
        }, 5500);
    });

    // Mood chart
    var canvas = document.getElementById("moodChart");
    if (canvas && window.Chart) {
        var labels = JSON.parse(canvas.dataset.labels || "[]");
        var scores = JSON.parse(canvas.dataset.scores || "[]");

        // Build a point-by-point color gradient based on the mood value
        var pointColors = scores.map(function (v) {
            if (v === null || v === undefined) return "rgba(0,0,0,0)";
            if (v <= 3) return "#5a6b7a";
            if (v <= 5) return "#0d7c66";
            if (v <= 7) return "#6ba889";
            if (v <= 9) return "#ff9b6a";
            return "#ff7a4a";
        });
        var pointColorsNonNull = pointColors.filter(function (c) { return c !== "rgba(0,0,0,0)"; });

        // Gradient fill under the line
        var ctx = canvas.getContext("2d");
        var gradient = ctx.createLinearGradient(0, 0, 0, 240);
        gradient.addColorStop(0, "rgba(13,124,102,.22)");
        gradient.addColorStop(1, "rgba(13,124,102,0)");

        new Chart(ctx, {
            type: "line",
            data: {
                labels: labels.map(function (l) {
                    var d = new Date(l);
                    return d.toLocaleDateString(undefined, { month: "short", day: "numeric" });
                }),
                datasets: [{
                    label: "Mood",
                    data: scores,
                    borderColor: "#0d7c66",
                    backgroundColor: gradient,
                    fill: true,
                    tension: 0.35,
                    spanGaps: true,
                    pointBackgroundColor: pointColors,
                    pointBorderColor: "#fff",
                    pointBorderWidth: 2,
                    pointRadius: function (ctx) {
                        return ctx.parsed && ctx.parsed.y !== null ? 5 : 0;
                    },
                    pointHoverRadius: 7,
                    borderWidth: 2.5,
                }],
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false },
                    tooltip: {
                        backgroundColor: "#0f2a2e",
                        titleFont: { family: "Inter", size: 12 },
                        bodyFont: { family: "Inter", size: 13 },
                        padding: 10,
                        displayColors: false,
                        callbacks: {
                            label: function (ctx) {
                                return ctx.parsed.y === null ? "No entry" : ctx.parsed.y + "/10";
                            },
                        },
                    },
                },
                scales: {
                    y: { min: 0, max: 10, ticks: { stepSize: 2, color: "#8a99a4", font: { family: "JetBrains Mono", size: 10 } }, grid: { color: "rgba(0,0,0,.04)" } },
                    x: { ticks: { color: "#8a99a4", font: { family: "JetBrains Mono", size: 10 } }, grid: { display: false } },
                },
            },
        });
    }

    // Guided breathing animation
    var breathing = document.getElementById("breathingCircle");
    if (breathing) {
        var phaseEl = document.getElementById("breathingPhase");
        var countEl = document.getElementById("breathingCount");
        var cyclesEl = document.getElementById("breathingCycles");
        var startBtn = document.getElementById("breathingStart");
        var logBtn = document.getElementById("breathingLog");

        var running = false;
        var phaseIdx = 0;
        var phases = [
            { name: "Breathe in", duration: 4000, scale: 1.45 },
            { name: "Hold", duration: 4000, scale: 1.45 },
            { name: "Breathe out", duration: 6000, scale: 1.0 },
            { name: "Rest", duration: 2000, scale: 1.0 },
        ];
        var elapsedMs = 0;
        var cycles = 0;

        function resetVisuals() {
            breathing.style.transform = "scale(1)";
            phaseEl.textContent = "Press start";
            countEl.textContent = "0";
            cyclesEl.textContent = "0";
        }
        resetVisuals();

        function loop() {
            if (!running) return;
            var phase = phases[phaseIdx];
            breathing.style.transform = "scale(" + phase.scale + ")";
            phaseEl.textContent = phase.name;
            countEl.textContent = Math.ceil(phase.duration / 1000);
            setTimeout(function () {
                if (!running) return;
                elapsedMs += phase.duration;
                if (phaseIdx === 0) { cycles += 1; cyclesEl.textContent = String(cycles); }
                phaseIdx = (phaseIdx + 1) % phases.length;
                loop();
            }, phase.duration);
        }

        startBtn.addEventListener("click", function () {
            if (running) {
                running = false;
                startBtn.textContent = "Resume";
                return;
            }
            running = true;
            startBtn.textContent = "Pause";
            loop();
        });

        if (logBtn) {
            logBtn.addEventListener("click", function () {
                var seconds = Math.round(elapsedMs / 1000);
                var durationField = document.querySelector("#wellnessLogForm input[name=duration_seconds]");
                if (durationField) durationField.value = String(seconds);
                var activityField = document.querySelector("#wellnessLogForm input[name=activity]");
                if (activityField) activityField.value = "breathing";
            });
        }
    }
})();