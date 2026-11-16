//za vsako skupino svoja vprašanja
const questions = {

    stars: [
        "Kdaj si bil/a prvič zares ponosen/ponosna name?",
        "Kateri moj spomin iz otroštva ti je najbolj ostal v spominu?",
        "Kaj je nekaj, česar mi mogoče še nikoli nisi povedal/a?",
        "Kaj bi mi svetoval/a za prihodnost?",
        "Kaj bi želel/a, da si vedno zapomnim o tebi in najinem odnosu?"
    ],

    sorojenec: [
        "Kateri najin skupni spomin ti je najljubši?",
        "Kaj sva kot otroka najraje počela skupaj?",
        "Kateri moj trenutek te je najbolj nasmejal?",
        "Kaj najbolj ceniš pri najinem odnosu?",
        "Kaj bi želel/a, da nikoli ne pozabim?"
    ],

    stariStarsi: [
        "Katerega trenutka z mano se najraje spominjaš?",
        "Kako je izgledalo tvoje otroštvo?",
        "Kaj je najpomembnejša stvar, ki si se je naučil/a v življenju?",
        "Kaj bi mi svetoval/a za prihodnost?",
        "Kaj bi želel/a, da o tebi vedo tudi prihodnje generacije?"
    ],

    partner: [
        "Kaj si si mislil/a, ko sva se prvič spoznala?",
        "Kateri najin skupni trenutek ti je najljubši?",
        "Kaj pri meni najbolj ceniš?",
        "Kje naju vidiš čez nekaj let?",
        "Kaj bi želel/a, da se vedno spominjam o najinem odnosu?"
    ],

    prijatelj: [
        "Kako se spominjaš najinega prvega srečanja?",
        "Katera skupna dogodivščina ti je najbolj ostala v spominu?",
        "Kateri trenutek z mano te je najbolj nasmejal?",
        "Kaj najbolj ceniš pri najinem prijateljstvu?",
        "Kaj bi mi želel/a povedati za prihodnost?"
    ],

    drugo: [
        "Katerega skupnega trenutka se najraje spominjaš?",
        "Kaj pri meni najbolj ceniš?",
        "Kateri dogodek z mano ti je najbolj ostal v spominu?",
        "Kaj bi mi svetoval/a za prihodnost?",
        "Kaj bi želel/a, da si vedno zapomnim?"
    ]
};


//kamera, zvok, tajmer, gumbi za snemat pa končat, progress, naslovi

const homeScreen = document.getElementById("homeScreen");
const recordScreen = document.getElementById("recordScreen");
const finishScreen = document.getElementById("finishScreen");

const personCards = document.querySelectorAll(".person-card");

const camera = document.getElementById("camera");
const cameraPlaceholder = document.getElementById("cameraPlaceholder");

const question = document.getElementById("question");
const currentNumber = document.getElementById("currentNumber");
const questionIndex = document.getElementById("questionIndex");

const timerElement = document.getElementById("timer");

const recordButton = document.getElementById("recordButton");
const recordButtonText = document.getElementById("recordButtonText");

const nextButton = document.getElementById("nextButton");
const retryButton = document.getElementById("retryButton");

const recordingBadge = document.getElementById("recordingBadge");

const progressFill = document.getElementById("progressFill");
const progressText = document.getElementById("progressText");

const statusTitle = document.getElementById("statusTitle");
const statusText = document.getElementById("statusText");

const backButton = document.getElementById("backButton");



// spremenljivke

let selectedGroup = null;

let currentQuestion = 0;

let stream = null;

let mediaRecorder = null;

let recordedChunks = [];

let recordedVideos = [];

let timerInterval = null;

let remainingTime = 90;

let isRecording = false;
let sessionId = crypto.randomUUID();


//ko izbere uporabnik skupino se izbrana skupina odpre

personCards.forEach(card => {

    card.addEventListener("click", async () => {

        selectedGroup = card.dataset.group;

        currentQuestion = 0;

        sessionId = crypto.randomUUID();
        recordedVideos = [];

        changeScreen(recordScreen);

        showQuestion();

        await startCamera();

    });

});


//ko se zaslon zameja

function changeScreen(screen) {

    document.querySelectorAll(".screen")
        .forEach(item => item.classList.remove("active"));

    screen.classList.add("active");

    window.scrollTo({
        top: 0,
        behavior: "smooth"
    });

}


//dovoljenje za kamero
async function startCamera() {

    try {

        stream = await navigator.mediaDevices.getUserMedia({

            video: true,

            audio: true

        });

        camera.srcObject = stream;

        cameraPlaceholder.classList.add("hidden");

    }

    catch (error) {

        cameraPlaceholder.innerHTML = `
            <div class="camera-placeholder-icon">⚠️</div>
            <h3>Kamera ni dostopna</h3>
            <p>Dovoli uporabo kamere in mikrofona.</p>
        `;

        console.error(error);

    }

}


//vprašanje

function showQuestion() {

    question.textContent =
        questions[selectedGroup][currentQuestion];

    const number = currentQuestion + 1;

    currentNumber.textContent = number;

    questionIndex.textContent = number;


    const progress = number * 20;

    progressFill.style.width = progress + "%";

    progressText.textContent = progress + " %";


    resetRecordingUI();

}


//začetek pa konec snemanja

recordButton.addEventListener("click", () => {

    if (!isRecording) {

        startRecording();

    }

    else {

        stopRecording();

    }

});


//da začneš snemat
function startRecording() {

    if (!stream) {

        alert("Kamera še ni pripravljena.");

        return;

    }


    recordedChunks = [];


    mediaRecorder = new MediaRecorder(stream);


    mediaRecorder.ondataavailable = event => {

        if (event.data.size > 0) {

            recordedChunks.push(event.data);

        }

    };


    mediaRecorder.onstop = recordingFinished;


    mediaRecorder.start();


    isRecording = true;


    recordingBadge.classList.remove("hidden");


    recordButtonText.textContent =
        "Ustavi snemanje";


    statusTitle.textContent =
        "Snemanje poteka";


    statusText.textContent =
        "Govori sproščeno. Snemanje lahko kadarkoli ustaviš.";


    startTimer();

}


//tajmer

function startTimer() {

    remainingTime = 90;

    updateTimer();


    timerInterval = setInterval(() => {

        remainingTime--;

        updateTimer();


        if (remainingTime <= 0) {

            stopRecording();

        }

    }, 1000);

}


function updateTimer() {

    const minutes =
        Math.floor(remainingTime / 60);

    const seconds =
        remainingTime % 60;


    timerElement.textContent =
        String(minutes).padStart(2, "0")
        +
        ":"
        +
        String(seconds).padStart(2, "0");

}


//za končanje snemanja

function stopRecording() {

    if (!mediaRecorder || !isRecording) {

        return;

    }


    mediaRecorder.stop();


    clearInterval(timerInterval);


    isRecording = false;


    recordingBadge.classList.add("hidden");

}


//že končano snemanje 

function recordingFinished() {

    const videoBlob = new Blob(

        recordedChunks,

        {
            type: "video/webm"
        }

    );


    recordedVideos[currentQuestion] =
        videoBlob;


    statusTitle.textContent =
        "Odgovor je posnet";


    statusText.textContent =
        "Če si z odgovorom zadovoljen/a, lahko nadaljuješ.";


    recordButton.classList.add("hidden");

    retryButton.classList.remove("hidden");

    nextButton.classList.remove("hidden");


    timerElement.textContent =
        "01:30";


    // video se bo na tem delu poslav flask python serverju
}


//ponovno snemanje

retryButton.addEventListener("click", () => {

    recordedVideos[currentQuestion] =
        null;

    resetRecordingUI();

});


//next question

nextButton.addEventListener("click", async () => {

    const videoBlob = recordedVideos[currentQuestion];

    const uspesno = await uploadVideo(videoBlob);

    if (!uspesno) {
        return;
    }

    currentQuestion++;

    if (currentQuestion < 5) {
        showQuestion();
    }
    else {
        finishRecording();
    }

});


//reset snemanja

function resetRecordingUI() {

    isRecording = false;

    remainingTime = 90;


    clearInterval(timerInterval);


    timerElement.textContent =
        "01:30";


    recordingBadge.classList.add("hidden");


    recordButton.classList.remove("hidden");

    retryButton.classList.add("hidden");

    nextButton.classList.add("hidden");


    recordButtonText.textContent =
        "Začni snemanje";


    statusTitle.textContent =
        "Si pripravljen/a?";


    statusText.textContent =
        "Ko si pripravljen/a, pritisni spodnji gumb. Posnetek je lahko dolg največ minuto in pol.";

}


//zakluček vseh vprašanj

function finishRecording() {

    stopCamera();


    changeScreen(finishScreen);
//tu bo python flask kontaktiral AI + FFmpeg.
    setTimeout(() => {

        videoFinished();

    }, 3000);

}


//ustavi kamero
function stopCamera() {

    if (stream) {

        stream.getTracks().forEach(track => {

            track.stop();

        });

    }

}

//pripravljen video
function videoFinished() {

    document
        .getElementById("processingBox")
        .classList.add("hidden");


    document
        .getElementById("downloadArea")
        .classList.remove("hidden");


//tu se bo prikazal da lahk preneseš video

    const videoURL =
        "https....";


    createQRCode(videoURL);

}


//qr koda
function createQRCode(url) {

    const qrContainer =
        document.getElementById("qrcode");


    qrContainer.innerHTML = "";


    new QRCode(qrContainer, {

        text: url,

        width: 170,

        height: 170

    });

}


//prrenos
document
    .getElementById("downloadButton")
    .addEventListener("click", () => {

        alert(
            "Kasneje bo ta gumb prenesel končni MP4 video."
        );

    });


//nazaj gumbek
backButton.addEventListener("click", () => {

    const confirmBack = confirm(
        "Če greš nazaj, bodo trenutni posnetki izbrisani. Ali želiš nadaljevati?"
    );


    if (confirmBack) {

        stopCamera();

        recordedVideos = [];

        changeScreen(homeScreen);

    }

});


//to bo za flask funkcijo
async function uploadVideo(videoBlob) {

    const formData =
        new FormData();


    formData.append(
        "video",
        videoBlob,
        `odgovor_${currentQuestion + 1}.webm`
    );
    formData.append("skupina", selectedGroup);
    formData.append("vprasanje", currentQuestion + 1);
    formData.append("session_id", sessionId);


    try {

        const response = await fetch(
            "/upload",
            {

                method: "POST",

                body: formData

            }
        );


        const result = await response.json();

    if (!response.ok) {
    throw new Error(result.error || "Shranjevanje videa ni uspelo.");
    }

    console.log("Video uspešno shranjen:", result);

    return true;
    }

    catch (error) {
    console.error("Napaka pri nalaganju videa:", error);

    alert("Videoposnetka ni bilo mogoče shraniti. Poskusi znova.");

    return false;
} 
}  