import { displayState, changeWaitingText } from "./menu.js";

const sleep = (ms) => new Promise(r => setTimeout(r, ms));

export function connect() {
    displayState("waiting")
    const proto = location.protocol === "https:" ? "wss" : "ws";
    const ws = new WebSocket(`${proto}://${location.host}/ws/lobby`);
    changeWaitingText("Установка соединения...")
    ws.onopen = async () => {await sleep(500); changeWaitingText("Установка соединения... успешно")};
    ws.onerror = async () => {await sleep(500); changeWaitingText("Установка соединения... ошибка")};
    ws.onclose = async () => {await sleep(500); changeWaitingText("Установка соединения... закрыто")};

    ws.onmessage = (event) => {
        if (typeof event.data !== "string") return;
        //переделать потом. Чтобы проверялось есть ли токен, если есть отправлять его при вебсокете
        //если нету то запрашивать
        let msg;
        try { msg = JSON.parse(event.data); }
        catch (e) { console.warn("Not JSON:", event.data); return; };
        switch (true) {
            case 'token' in msg:
                sessionStorage.setItem('token', msg.token);
                await sleep(500);
                changeWaitingText("Ожидание игроков...");
                break;
            case 'players' in msg:
                await sleep(500); 
                changeWaitingText(`Ожидание игроков. ${msg.players} из 5`);
                break
            case 'state' in msg:
                if (msg.state === "leave") {
                    changeWaitingText("Игроков не набралось. Возращение в меню...");
                    await sleep(500)
                    displayState("menu")
                } else if (msg.state === "start") {
                    location.href('/game')
                }
                break
            default:
                break;
        }
    };
}