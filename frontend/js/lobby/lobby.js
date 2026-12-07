import { initMap } from "../map.js"; 
import { startMenuAppearence, displayState } from "./menu.js";
import { connect } from "./toServer.js";

const lobbyPlaces = [[44.005216749397505, 56.3265313629756], [43.98044630810523, 56.32650112499462], [43.97692744837764, 56.304445874486106], [43.98519044693012, 56.30826822357818], [43.94502883664393, 56.29886726829892], [43.988781853643104, 56.32873384017441], [43.96424761320327, 56.335137633808216], [43.923238549629104, 56.26906376149984]]
const map = initMap(lobbyPlaces[Math.floor(Math.random() * lobbyPlaces.length)]);

rotateCamera(0)
startMenuAppearence()


//Смена локации каждые 15 секунд
let timerID;

function schedule() {
    timerID = setTimeout(async () => {
        await changePosition();
        schedule();
    }, 16500);
};

function reset() {
    clearTimeout(timerID);
    schedule();
}

async function changePosition() {
    reset();
    var next;
    do { next = lobbyPlaces[Math.floor(Math.random() * lobbyPlaces.length)];
    } while ( next == map.getCenter().toArray() );

    const css = document.querySelector('#blackscreen');
    css.style.opacity = "1";
    await sleep(1000);
    map.jumpTo({ center: next });
    await sleep(500);
    css.style.opacity = "0";
}

function sleep(time) {
    return new Promise((resolve) => setTimeout(resolve, time));
};

schedule()

//вращение камеры вокруг координаты
function rotateCamera(timestamp) {
    map.rotateTo( (timestamp / 100) % 360, { duration: 0 } );
    requestAnimationFrame(rotateCamera);
}


//логика кнопок
document.getElementById("connect_btn").addEventListener("click", () => { connect() });
document.getElementById("credits_btn").addEventListener("click", () => { displayState("credits"); });
document.getElementById("decline_btn").addEventListener("click", () => { displayState("main"); });
document.getElementById("changePos_btn").addEventListener("click", changePosition);