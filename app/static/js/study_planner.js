
document.addEventListener("DOMContentLoaded", function () {

    // ==========================================
    // LARGE STUDY REACTION POP-UP
    // This is for the "I can see..." messages.
    // ==========================================

    const reactionStyles = document.createElement("style");

    reactionStyles.textContent = `
        .study-reaction-popup {
            position: fixed;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%) scale(0.9);
            z-index: 100000;
            width: min(850px, 90%);
            padding: 45px 35px;
            border-radius: 25px;
            background: #ffffff;
            color: #17132b;
            text-align: center;
            font-size: clamp(32px, 5vw, 55px);
            font-weight: 800;
            line-height: 1.4;
            box-shadow: 0 20px 70px rgba(0, 0, 0, 0.3);
            opacity: 0;
            visibility: hidden;
            transition: opacity 0.25s ease, transform 0.25s ease,
                        visibility 0.25s ease;
        }

        .study-reaction-popup.show {
            opacity: 1;
            visibility: visible;
            transform: translate(-50%, -50%) scale(1);
        }

        .reminder-settings {
            display: flex;
            align-items: center;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 15px;
            margin-bottom: 25px;
            padding: 20px;
            background: #ffffff;
            border-radius: 16px;
        }

        .reminder-settings h3 {
            margin: 0 0 5px;
        }

        .reminder-settings p {
            margin: 0;
        }

        #reminder-status {
            width: 100%;
        }
    `;

    document.head.appendChild(reactionStyles);

    const reactionPopup = document.createElement("div");
    reactionPopup.className = "study-reaction-popup";
    reactionPopup.id = "study-reaction-popup";

    document.body.appendChild(reactionPopup);

    let reactionTimeout;

    function showStudyReaction(message) {
        reactionPopup.textContent = message;
        reactionPopup.classList.add("show");

        clearTimeout(reactionTimeout);

        reactionTimeout = setTimeout(function () {
            reactionPopup.classList.remove("show");
        }, 4000);
    }


    // ==========================================
    // REMINDER SOUND
    // ==========================================

    let audioContext = null;

    function playReminderSound() {
        try {
            const AudioContextClass =
                window.AudioContext || window.webkitAudioContext;

            if (!AudioContextClass) return;

            if (!audioContext) {
                audioContext = new AudioContextClass();
            }

            audioContext.resume().then(function () {
                const oscillator = audioContext.createOscillator();
                const gain = audioContext.createGain();

                oscillator.type = "sine";
                oscillator.frequency.value = 880;

                gain.gain.setValueAtTime(
                    0.0001,
                    audioContext.currentTime
                );

                gain.gain.exponentialRampToValueAtTime(
                    0.2,
                    audioContext.currentTime + 0.05
                );

                gain.gain.exponentialRampToValueAtTime(
                    0.0001,
                    audioContext.currentTime + 0.8
                );

                oscillator.connect(gain);
                gain.connect(audioContext.destination);

                oscillator.start();
                oscillator.stop(audioContext.currentTime + 0.8);
            }).catch(function () {});

        } catch (error) {
            console.log("Reminder sound unavailable.");
        }
    }


    // ==========================================
    // ENABLE REMINDERS
    // ==========================================

    const enableButton =
        document.getElementById("enable-reminders");

    const reminderStatus =
        document.getElementById("reminder-status");

    let remindersEnabled = false;

    async function enableReminders() {

        if (!("Notification" in window)) {
            if (reminderStatus) {
                reminderStatus.textContent =
                    "Your browser does not support notifications.";
            }
            return;
        }

        if (Notification.permission === "denied") {
            if (reminderStatus) {
                reminderStatus.textContent =
                    "Notifications are blocked. Allow them in your browser settings.";
            }
            return;
        }

        if (Notification.permission === "default") {
            const permission = await Notification.requestPermission();

            if (permission !== "granted") {
                if (reminderStatus) {
                    reminderStatus.textContent =
                        "Please allow notifications to receive study reminders.";
                }
                return;
            }
        }

        remindersEnabled = true;

        const AudioContextClass =
            window.AudioContext || window.webkitAudioContext;

        if (AudioContextClass && !audioContext) {
            audioContext = new AudioContextClass();
            await audioContext.resume();
        }

        if (reminderStatus) {
            reminderStatus.textContent =
                "Study reminders are enabled!";
        }

        if (enableButton) {
            enableButton.textContent = "Reminders Enabled";
            enableButton.disabled = true;
        }

        checkStudyReminders();
    }

    if (enableButton) {
        enableButton.addEventListener("click", enableReminders);

        if (
            "Notification" in window &&
            Notification.permission === "granted"
        ) {
            remindersEnabled = true;
            enableButton.textContent = "Reminders Enabled";
            enableButton.disabled = true;

            if (reminderStatus) {
                reminderStatus.textContent =
                    "Study reminders are enabled!";
            }
        }
    }


    // ==========================================
    // AUTOMATIC STUDY REMINDERS
    // ==========================================

    function checkStudyReminders() {

        if (!remindersEnabled) return;

        const now = Date.now();

        const sessionCards = document.querySelectorAll(
            ".course-card[data-session-id]"
        );

        sessionCards.forEach(function (card) {

            const sessionId = card.dataset.sessionId;
            const sessionTitle = card.dataset.sessionTitle;

            const sessionStart = new Date(
                card.dataset.sessionStart
            ).getTime();

            if (
                card.dataset.sessionStatus !== "Scheduled" ||
                Number.isNaN(sessionStart)
            ) {
                return;
            }

            const reminderTime =
                sessionStart - (10 * 60 * 1000);

            const reminderKey =
                "studyspace-reminder-v4-" + sessionId;

            if (
                now >= reminderTime &&
                now < sessionStart &&
                !localStorage.getItem(reminderKey)
            ) {

                localStorage.setItem(reminderKey, "sent");

                // Original browser notification.
                // Its size and appearance are not changed.
                const notification = new Notification(
                    "StudySpace Reminder",
                    {
                        body: sessionTitle +
                            " starts in 10 minutes. Get ready!",
                        icon: "/static/images/studyspace-logo.png"
                    }
                );

                // Close the browser notification after 5 seconds
                // where the browser supports programmatic closing.
                setTimeout(function () {
                    notification.close();
                }, 5000);

                // Play the original reminder sound.
                playReminderSound();
            }
        });
    }

    checkStudyReminders();

    setInterval(checkStudyReminders, 15000);


    // ==========================================
    // STUDY SESSION COUNTDOWN
    // ==========================================

    const timers = document.querySelectorAll(".session-timer");

    timers.forEach(function (timer) {

        const startedAt = new Date(
            timer.dataset.startedAt
        ).getTime();

        const durationSeconds = Number(
            timer.dataset.durationSeconds
        );

        const card = timer.closest(".course-card");

        const endForm = card
            ? card.querySelector(".end-session-form")
            : null;

        if (
            Number.isNaN(startedAt) ||
            Number.isNaN(durationSeconds) ||
            !endForm
        ) {
            timer.textContent = "Timer unavailable";
            return;
        }

        const finishTime =
            startedAt + durationSeconds * 1000;

        let submitted = false;

        function updateTimer() {

            const remainingMilliseconds =
                finishTime - Date.now();

            if (remainingMilliseconds <= 0) {

                timer.textContent = "00:00:00";

                if (!submitted) {
                    submitted = true;
                    endForm.requestSubmit();
                }

                return;
            }

            const totalSeconds = Math.floor(
                remainingMilliseconds / 1000
            );

            const hours = Math.floor(totalSeconds / 3600);

            const minutes = Math.floor(
                (totalSeconds % 3600) / 60
            );

            const seconds = totalSeconds % 60;

            timer.textContent = [
                String(hours).padStart(2, "0"),
                String(minutes).padStart(2, "0"),
                String(seconds).padStart(2, "0")
            ].join(":");
        }

        updateTimer();

        const timerInterval = setInterval(function () {

            updateTimer();

            if (submitted) {
                clearInterval(timerInterval);
            }

        }, 1000);

    });


    // ==========================================
    // SHOW REACTION AFTER STUDY SESSION ENDS
    // ==========================================

    const flashMessages = document.querySelectorAll(
        ".flash-message"
    );

    flashMessages.forEach(function (flash) {

        const message = flash.textContent.trim();

        const reactions = [
            "I can see you're aiming for a very low CGPA.",
            "Lazy bum, why'd you stop?",
            "You're so close!",
            "Toor!",
            "Congrats. you did it"
        ];

        const matchedReaction = reactions.find(function (reaction) {
            return message.includes(reaction);
        });

        if (matchedReaction) {
            showStudyReaction(matchedReaction);
        }
    });

});
