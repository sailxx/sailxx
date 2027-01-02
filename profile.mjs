import { esc } from "./kit.mjs";

const INK = "#22232a";
const MUTED = "#495160";
const RED = "#92464b";

function panel(height, label, content) {
  return `<svg xmlns="http://www.w3.org/2000/svg" width="880" height="${height}" viewBox="0 0 880 ${height}" role="img" aria-label="${esc(label)}">
<rect x=".5" y=".5" width="879" height="${height - 1}" rx="24" fill="#fffdf9" stroke="#ded8cc"/>
${content}
</svg>
`;
}

function snowfall() {
  // Two repeating tiles keep the particle density constant across loop boundaries.
  return [0, 1].map((layer) => {
    const height = layer === 0 ? 88 : 132;
    let seed = 41 + layer * 113;
    const random = () => {
      seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
      return seed / 2 ** 32;
    };
    const flakes = Array.from({ length: layer === 0 ? 11 : 9 }, () => {
      const x = (random() * 265 - 7).toFixed(1);
      const y = Math.floor(random() * height);
      const size = (layer + .65 + random() * 1.25).toFixed(1);
      const opacity = (.25 + random() * .38).toFixed(2);
      return `<rect x="${x}" y="${y}" width="${size}" height="${size}" rx=".5" opacity="${opacity}"/>`;
    }).join("");
    const tiles = Array.from({ length: 264 / height + 1 }, (_, index) =>
      `<g transform="translate(0 ${(index - 1) * height})">${flakes}</g>`
    ).join("");
    return `<g class="snow snow-${layer}" style="--fall:${height}px" fill="#f3f7ff">${tiles}</g>`;
  }).join("");
}

const MOTION = `<style>
.snow{animation:snowfall 10s linear infinite}
.snow-1{animation-delay:-4s}
.portrait-head,.portrait-cup,.winter-hat{transform-box:fill-box}
.portrait-head{transform-origin:50% 93%;animation:nod 10s ease-in-out infinite}
.portrait-cup{transform-origin:0 85%;animation:toast 10s ease-in-out infinite}
.winter-hat{transform-origin:48% 93%;animation:hat-sway 10s ease-in-out infinite}
.portrait-eyes{animation:blink 10s step-end infinite}
.portrait-lids{opacity:0;animation:lids 10s step-end infinite}
.portrait-steam{fill:#fff4dc;opacity:0;animation:steam 5s ease-out infinite}
.steam-1{animation-delay:-1.67s}.steam-2{animation-delay:-3.33s}
@keyframes snowfall{from{transform:translateY(0)}to{transform:translateY(var(--fall))}}
@keyframes nod{0%,12%,58%,100%{transform:none}32%{transform:rotate(2deg) translateY(.5px)}78%{transform:rotate(-.8deg)}}
@keyframes toast{0%,12%,58%,100%{transform:none}32%{transform:translateY(-4px) rotate(-5deg)}}
@keyframes hat-sway{0%,15%,66%,100%{transform:none}36%{transform:rotate(1.7deg)}80%{transform:rotate(-1.3deg)}}
@keyframes blink{0%,31%,83%,100%{opacity:1}30%,82%{opacity:0}}
@keyframes lids{0%,31%,83%,100%{opacity:0}30%,82%{opacity:1}}
@keyframes steam{0%,100%{opacity:0}24%{opacity:.55}100%{transform:translate(8px,-24px)}}
@media (prefers-reduced-motion:reduce){
  .snow,.portrait-head,.portrait-cup,.winter-hat,.portrait-eyes,.portrait-lids,.portrait-steam{animation:none}
  .steam-0{opacity:.32}
}
</style>`;

export function winterHero({ outlineText: text }, portrait) {
  return panel(312, "Vlad Arkhitkov (@sailxx). Full-stack developer. Desktop tools and cross-platform apps.", `
${MOTION}
<defs>
  <clipPath id="window"><rect width="264" height="264" rx="14"/></clipPath>
  <linearGradient id="sky" x2="0" y2="1">
    <stop stop-color="#172033"/><stop offset="1" stop-color="#384862"/>
  </linearGradient>
  <radialGradient id="halo">
    <stop stop-color="#536781"/><stop offset="1" stop-color="#536781" stop-opacity="0"/>
  </radialGradient>
</defs>
<g transform="translate(24 24)" clip-path="url(#window)">
  <rect width="264" height="264" fill="url(#sky)"/>
  <ellipse cx="113" cy="135" rx="140" ry="138" fill="url(#halo)"/>
  <path d="M0 192h24v-10h22v-8h32v10h25v11h39v-10h32v-14h26v-10h28v12h24v10h12v81H0Z" fill="#62738b"/>
  <path d="M0 210h28v-6h36v-10h28v9h25v17h53v-8h32v-10h38v-11h24v73H0Z" fill="#9baabe"/>
  <path d="M0 231h32v-10h24v12h42v8h57v-8h44v-9h65v40H0Z" fill="#dce4ec"/>
  ${snowfall()}
  <ellipse cx="126" cy="240" rx="47" ry="7" fill="#283952" opacity=".23"/>
  <g transform="translate(42 -9) scale(.67)" shape-rendering="crispEdges">${portrait}</g>
</g>
<path d="M326 82h32" stroke="#a65b5f" stroke-width="2" stroke-linecap="round"/>
${text(371, 88, "@sailxx", { size: 19, mono: true, weight: 600, fill: RED })}
${text(325, 156, "Vlad Arkhitkov", { size: 62, weight: 800, fill: INK })}
${text(328, 205, "Full-stack developer", { size: 31, weight: 600, fill: INK })}
${text(328, 244, "Desktop tools and cross-platform apps", { size: 24, fill: MUTED })}
`);
}
