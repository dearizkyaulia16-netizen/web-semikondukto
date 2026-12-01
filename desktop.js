
document.addEventListener("DOMContentLoaded", function () {

    const main = document.querySelector(".main");
    const sidebar = document.querySelector(".sidebar");

    if (!main) return;

    if (sidebar) sidebar.style.display = "none";

    const apps = [
        { id: "learning", title: "Physics Library", icon: "🔬" },
        { id: "home", title: "Silicon Universe", icon: "⚛️" },
        { id: "upload", title: "Electric Analyzer", icon: "⚡" },
        { id: "grafik", title: "Wave Laboratory", icon: "〰️" },
        { id: "tabel", title: "Material Database", icon: "🧪" },
        { id: "documentation", title: "System Blueprint", icon: "💠" }
    ];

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

    // MEMBUKA PHYSICS LIBRARY
    function showLearning() {
        document.querySelectorAll(".app-window").forEach(win => {
            win.classList.remove("active");
            win.hidden = true;
        });

        const learning = document.getElementById("learning");

        if (learning) {
            learning.hidden = false;
            learning.style.setProperty("display", "block", "important");
            learning.style.visibility = "visible";
            learning.style.opacity = "1";
        }

        main.scrollTop = 0;
    }

    // MEMBUKA WINDOW APLIKASI
    function openWindow(windowBox) {
        document.querySelectorAll(".app-window").forEach(win => {
            win.classList.remove("active");
            win.hidden = true;
        });

        const learning = document.getElementById("learning");

        if (learning) {
            learning.hidden = true;
            learning.style.setProperty("display", "none", "important");
        }

        windowBox.classList.add("active");
        windowBox.hidden = false;
        windowBox.style.removeProperty("display");
        windowBox.style.zIndex = 1000;
    }

    // MEMBUAT APLIKASI
    apps.forEach(function (app, index) {

        const content = document.getElementById(app.id);

        console.log("APP:", app.id, "CONTENT:", content);

        if (!content) return;

        // PHYSICS LIBRARY
        if (app.id === "learning") {

            content.classList.add("desktop-learning");
            main.appendChild(content);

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

            return;
        }

        // WINDOW APLIKASI LAIN
        const windowBox = document.createElement("div");
        windowBox.className = "app-window";
        windowBox.id = "window-" + app.id;
        windowBox.hidden = true;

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

        // IKON DESKTOP
        const icon = document.createElement("button");
        icon.className = "desktop-icon";
        icon.innerHTML = `<span>${app.icon}</span><small>${app.title}</small>`;
        icon.addEventListener("click", function () {
            openWindow(windowBox);
        });

        desktopIcons.appendChild(icon);

        // TOMBOL TASKBAR
        const taskButton = document.createElement("button");
        taskButton.textContent = app.icon + " " + app.title;
        taskButton.className = "taskbar-app";

        taskButton.addEventListener("click", function () {
            openWindow(windowBox);
        });

        taskbarApps.appendChild(taskButton);

        // MINIMIZE
        titlebar.querySelector(".minimize").addEventListener("click", function () {
            windowBox.classList.remove("active");
            windowBox.hidden = true;
        });

        // MAXIMIZE
        titlebar.querySelector(".maximize").addEventListener("click", function () {
            windowBox.classList.toggle("maximized");
        });

        // CLOSE
        titlebar.querySelector(".close").addEventListener("click", function () {
            windowBox.classList.remove("active");
            windowBox.hidden = true;
        });

        // DRAG WINDOW
        let dragging = false;
        let offsetX = 0;
        let offsetY = 0;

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

        titlebar.addEventListener("pointercancel", function () {
            dragging = false;
        });

        // MENU START
        const menuItem = document.createElement("button");
        menuItem.textContent = app.icon + " " + app.title;

        menuItem.addEventListener("click", function () {
            openWindow(windowBox);
            startMenu.classList.remove("show");
        });

        startMenu.appendChild(menuItem);
    });

    // PENGHUBUNG DENGAN APP.JS
    window.openSemilabWindow = function (windowId) {
        const target = document.getElementById("window-" + windowId);

        if (target) {
            openWindow(target);
        }
    };

    // TOMBOL MULAI ANALISIS
    const startAnalysisButton = document.getElementById("startAnalysisButton");
    const analyzerWindow = document.getElementById("window-upload");

    if (startAnalysisButton && analyzerWindow) {
        startAnalysisButton.addEventListener("click", function (event) {
            event.preventDefault();
            openWindow(analyzerWindow);
        });
    }

    // TOMBOL START
    startButton.addEventListener("click", function () {
        startMenu.classList.toggle("show");
    });

    // JAM DESKTOP
    function updateClock() {
        clock.textContent = new Date().toLocaleTimeString("id-ID", {
            hour: "2-digit",
            minute: "2-digit"
        });
    }

    updateClock();
    setInterval(updateClock, 1000);

    // TAMPILAN PERTAMA
    showLearning();

});
