# Decisions

| # | Date | Decision | Reason | Revisit when |
|---|---|---|---|---|
| D1 | 2026-12-02 | First map is SPILLWAY (dam, drained reservoir, company town) | best total in the five-concept comparison; suits 1 m voxels; unused by reference maps | never, unless the main project vetoes the setting |
| D2 | 2026-12-02 | Map size 896 x 512, Y 32-223, origin at NW corner, positive coordinates | two region files, 6 s rebuilds, 800 m long axis | traversal timing (M6) says too small or too large |
| D3 | 2026-12-02 | Target Java 1.21.1 / DataVersion 3955, vanilla blocks only | long-lived modding version; worlds upgrade forward; no integration contract yet | main developer names version and loader |
| D4 | 2026-12-02 | Own Anvil/NBT writer instead of Amulet or other libraries | 300 lines, fast, verified in the real server; avoids a dependency with reported 1.21 problems | a format feature is needed that the writer lacks |
| D5 | 2026-12-02 | World is code + data; out/ is never edited or committed | reproducibility, reviewability, cheap iteration | never |
| D6 | 2026-12-02 | Lighting left to the server (`isLightOn=0`) | verified to relight all chunks; avoids writing a light engine | first-load cost becomes a problem |
| D7 | 2026-12-02 | Previews use ADVANTAGE colours and Cycles, not game textures | no Mojang assets in the pipeline or deliveries | an original resource pack exists |
| D8 | 2026-12-02 | Rivers are chains of level pools with stone riffles; east edge sealed with barrier blocks | Minecraft water cannot slope; guarantees zero leaking water | a custom fluid or decorative water mesh is available |
| D9 | 2026-12-02 | Dam face built in 3 m lifts (unclimbable steps) | reads as formwork lifts and keeps the face from being a staircase | movement model allows climbing 3 m |
| D10 | 2026-12-02 | Gameplay metadata is abstract (schema 0.1), positions absolute | ZODIAC systems are unknown; one translation relocates the map | main developer publishes a schema |
| D11 | 2026-12-02 | Props delivered as GLB + .blend + metadata with block placeholders in the world | in-game mesh path unknown | loader decision |
| D12 | 2026-12-02 | Accepting the Minecraft EULA flag inside the throwaway test server directory | required to run the official server for load tests; nothing is redistributed | owner objects |
| D13 | 2026-12-02 | Repository branch `hoplite/phigaleia-6510cfaf` holds the workspace; generated output excluded | persistence between sessions without large binaries | a dedicated ADVANTAGE repository is created |
