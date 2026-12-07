import { initMap } from "../map.js"; 

const map = initMap([44.005216749397505, 56.3265313629756]);

try {
    const response = await fetch(`${location.host}/game/map`)
    if (!response.ok) {
        throw new Error(`Response status: ${response.status}`);
    }

    const result = await response.json();
    console.log(result)
} catch (error) {
    console.error(error.message)
}