// анимация появления менюшек
export function startMenuAppearence() {
    let duration = 800;
    document.querySelector(".title").animate(
        [
            { transform: "translateY(-300px)"},
            { transform: "translateY(0)"}
        ],
        { duration: duration, easing: "ease-out", fill: "forwards" }
    );
    document.querySelector("#connect_btn").animate(
        [
            { transform: "translateY(300px)"},
            { transform: "translateY(0)"}
        ],
        { duration: duration, easing: "ease-out", fill: "forwards" }
    );
    document.querySelector(".foot_block").animate(
        [
            { transform: "translateY(300px)"},
            { transform: "translateY(0)"}
        ],
        { duration: duration, easing: "ease-out", fill: "forwards" }
    );
    document.querySelectorAll(".main_menu").forEach(el => {
        el.animate(
        [ { opacity: 0}, { opacity: 1} ],
        { duration: duration, easing: "ease-out", fill: "forwards" }
        );
    });
};


let curState = "main";

export function displayState(state) {
    if (curState === state) return;

    switch(curState){
        case "main":
            appearMainMenu(false);
            break;
        case "credits":
            appearCreditsMenu(false);
            appearDeclineBtn(false);
            break;
        case "waiting":
            appearWaitingMenu(false);
            appearDeclineBtn(false);
            break;
    };
    switch (state) {
        case "main":
            appearMainMenu(true);
            break;
        case "credits":
            appearCreditsMenu(true);
            appearDeclineBtn(true);
            break;
        case "waiting":
            appearWaitingMenu(true);
            appearDeclineBtn(true);
            break;
    };
    curState = state;
};



let duration = 300;

function appearMainMenu(state) {

    document.querySelectorAll(".main_menu").forEach(elem => {
        elem.animate( state
            ? [ { opacity: 0}, { opacity: 1} ] : [ { opacity: 1}, { opacity: 0} ],
            { duration: duration, easing: "ease-out", fill: "forwards" }
        ); 
        if (state) { elem.style.zIndex = 3; } 
            else { elem.style.zIndex = 0; }
    });
}

function appearCreditsMenu(state) {
    const elem = document.getElementById("credits")
    elem.animate( state
            ? [ { opacity: 0}, { opacity: 1} ] : [ { opacity: 1}, { opacity: 0} ],
            { duration: duration, easing: "ease-out", fill: "forwards" }
    );
    if (state) { elem.style.zIndex = 3; } 
        else { elem.style.zIndex = 0; }
}

function appearWaitingMenu(state) {
    const elem = document.getElementById("waiting")
    elem.animate( state
            ? [ { opacity: 0}, { opacity: 1} ] : [ { opacity: 1}, { opacity: 0} ],
            { duration: duration, easing: "ease-out", fill: "forwards" }
    );
    if (state) { elem.style.zIndex = 3; } 
        else { elem.style.zIndex = 0; }
};
export function changeWaitingText(text) { document.querySelector("#waiting h3").textContent = text; }

function appearDeclineBtn(state) {
    const elem = document.getElementById("decline_btn")
    elem.animate( state
            ? [ { opacity: 0}, { opacity: 1} ] : [ { opacity: 1}, { opacity: 0} ],
            { duration: duration, easing: "ease-out", fill: "forwards" }
    );
    if (state) { elem.style.pointerEvents = "auto"; elem.style.zIndex = 3; } 
        else { elem.style.pointerEvents = "none"; elem.style.zIndex = 0; }
};