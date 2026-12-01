
document.addEventListener("DOMContentLoaded", function () {

    const main = document.querySelector(".main");
    const sidebar = document.querySelector(".sidebar");

    if (!main) return;

    // Sembunyikan sidebar lama
    if (sidebar) sidebar.style.display = "none";

    // Daftar aplikasi
const apps = [
    { id: "learning", title: "Physics Library", icon: "🔬" },
    { id: "home", title: "Silicon Universe", icon: "⚛️" },
    { id: "upload", title: "Electric Analyzer", icon: "⚡" },
    { id: "grafik", title: "Wave Laboratory", icon: "〰️" },
    { id: "tabel", title: "Material Database", icon: "🧪" },
    { id: "documentation", title: "System Blueprint", icon: "💠" }
];

    // Tampilan desktop
    main.classList.add("retro-desktop");

    const desktopIcons = document.createElement("div");
    desktopIcons.className = "desktop-icons";

    const taskbar = document.createElement("div");
    taskbar.className = "retro-taskbar";

    const startButton = document.createElement("button");
    startButton.className = "start-button";
    startButton.textContent = "🪟 START";

    const taskbarApps = document.createElement("div");
    taskbarApps.className = "taskbar-apps";

    const clock = document.createElement("div");
    clock.className = "desktop-clock";

    taskbar.append(startButton, taskbarApps, clock);

    const startMenu = document.createElement("div");
    startMenu.className = "start-menu";
    startMenu.innerHTML = `
        <h3>⚛️ SEMILAB</h3>
        <p>Semiconductor Research Platform</p>
        <hr>
    `;

    main.prepend(desktopIcons);
    document.body.append(startMenu, taskbar);

    // Membuat jendela aplikasi
    apps.forEach(function (app, index) {

        const content = document.getElementById(app.id);
        console.log("APP:", app.id, "CONTENT:", content);
        if (!content) return;

    // Physics Library ditampilkan langsung di desktop
if (app.id === "learning") {
    content.classList.add("desktop-learning");
    main.appendChild(content);

    function showLearning() {
    document.querySelectorAll(".app-window").forEach(win => {
        win.classList.remove("active");
    });

    content.hidden = false;
    content.style.setProperty("display", "block", "important");
    content.style.visibility = "visible";
    content.style.opacity = "1";
    content.style.zIndex = "1";
}

    const icon = document.createElement("button");
    icon.className = "desktop-icon";
    icon.type = "button";
    icon.innerHTML = `<span>${app.icon}</span><small>${app.title}</small>`;
    icon.addEventListener("click", showLearning);
    desktopIcons.appendChild(icon);

    const taskButton = document.createElement("button");
    taskButton.textContent = app.icon + " " + app.title;
    taskButton.className = "taskbar-app";
    taskButton.addEventListener("click", showLearning);
    taskbarApps.appendChild(taskButton);

    const menuItem = document.createElement("button");
    menuItem.textContent = app.icon + " " + app.title;
    menuItem.addEventListener("click", function () {
        showLearning();
        startMenu.classList.remove("show");
    });
        startMenu.appendChild(menuItem);

    showLearning();
    main.scrollTop = 0;
    return;
    }
        const windowBox = document.createElement("div");
        windowBox.className = "app-window";
        windowBox.id = "window-" + app.id;

        windowBox.style.left = "50%";
        windowBox.style.top = "50%";
        windowBox.style.transform = "translate(-50%, -50%)";
        windowBox.style.zIndex = 10 + index;

        const titlebar = document.createElement("div");
        titlebar.className = "window-titlebar";

        titlebar.innerHTML = `
            <span>${app.icon} ${app.title}</span>
            <div class="window-controls">
                <button class="minimize">—</button>
                <button class="maximize">□</button>
                <button class="close">×</button>
            </div>
        `;

        const windowContent = document.createElement("div");
        windowContent.className = "window-content";

        windowContent.appendChild(content);
        windowBox.append(titlebar, windowContent);
        main.appendChild(windowBox);

        // Ikon desktop
        const icon = document.createElement("button");
        icon.className = "desktop-icon";
        icon.innerHTML = `<span>${app.icon}</span><small>${app.title}</small>`;

        icon.addEventListener("click", function () {
            openWindow(windowBox);
        });

        desktopIcons.appendChild(icon);

        // Tombol taskbar
        const taskButton = document.createElement("button");
        taskButton.textContent = app.icon + " " + app.title;
        taskButton.className = "taskbar-app";

        taskButton.addEventListener("click", function () {
            openWindow(windowBox);
        });

        taskbarApps.appendChild(taskButton);

        // Minimize
        titlebar.querySelector(".minimize").addEventListener("click", function () {
    windowBox.classList.remove("active");
});

        // Maximize
        titlebar.querySelector(".maximize").addEventListener("click", function () {
            windowBox.classList.toggle("maximized");
        });

        // Close
       titlebar.querySelector(".close").addEventListener("click", function () {
        windowBox.classList.remove("active");
        });

        // Drag window
        let dragging = false;
        let offsetX = 0;
        let offsetY = 0;

        titlebar.addEventListener("pointerdown", function (event) {
            if (event.target.closest("button")) return;
            if (windowBox.classList.contains("maximized")) return;

            dragging = true;
            offsetX = event.clientX - windowBox.offsetLeft;
            offsetY = event.clientY - windowBox.offsetTop;

            windowBox.style.zIndex = 1000;
            titlebar.setPointerCapture(event.pointerId);
        });

        titlebar.addEventListener("pointerdown", function (event) {
    if (event.target.closest("button")) return;
    if (windowBox.classList.contains("maximized")) return;

    dragging = true;

    const rect = windowBox.getBoundingClientRect();

    windowBox.style.transform = "none";
    windowBox.style.left = rect.left + "px";
    windowBox.style.top = rect.top + "px";

    offsetX = event.clientX - rect.left;
    offsetY = event.clientY - rect.top;

    windowBox.style.zIndex = 1000;
    titlebar.setPointerCapture(event.pointerId);
});

titlebar.addEventListener("pointermove", function (event) {
    if (!dragging) return;

    windowBox.style.left = (event.clientX - offsetX) + "px";
    windowBox.style.top = Math.max(0, event.clientY - offsetY) + "px";
});

titlebar.addEventListener("pointerup", function () {
    dragging = false;
});
        });

        // Menu Start
        const menuItem = document.createElement("button");
        menuItem.textContent = app.icon + " " + app.title;

        menuItem.addEventListener("click", function () {
            openWindow(windowBox);
            startMenu.classList.remove("show");
        });

        startMenu.appendChild(menuItem);

        // Physics Library dibuka pertama kali
windowBox.classList.toggle("active", app.id === "learning");
windowBox.hidden = false;
       });

    // PENGATURAN TAMPILAN AWAL
    document.querySelectorAll(".app-window").forEach(win => {
        win.classList.remove("active");
        win.hidden = true;
    });

    const learningPage = document.getElementById("learning");

    if (learningPage) {
        learningPage.hidden = false;
        learningPage.style.setProperty("display", "block", "important");
    }

    function openWindow(windowBox) {

    document.querySelectorAll(".app-window").forEach(function (win) {
        win.classList.remove("active");
        win.hidden = false;
        win.style.removeProperty("display");
        win.classList.remove("maximized");
    });

    windowBox.classList.add("active");
    windowBox.hidden = false;
    windowBox.style.removeProperty("display");
    windowBox.style.zIndex = 1000;
}

// Penghubung navigasi dari app.js
window.openSemilabWindow = function (windowId) {
    const target = document.getElementById("window-" + windowId);

    if (target) {
        openWindow(target);
    }
};
// Tombol Mulai Analisis
const startAnalysisButton = document.getElementById("startAnalysisButton");
const analyzerWindow = document.getElementById("window-upload");

if (startAnalysisButton && analyzerWindow) {
    startAnalysisButton.addEventListener("click", function (event) {
        event.preventDefault();
        openWindow(analyzerWindow);
    });
}

    startButton.addEventListener("click", function () {
        startMenu.classList.toggle("show");
    });

    function updateClock() {
        clock.textContent = new Date().toLocaleTimeString("id-ID", {
            hour: "2-digit",
            minute: "2-digit"
        });
    }

    updateClock();
    setInterval(updateClock, 1000);

});
