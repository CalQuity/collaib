"""Generate portable, fictional comparison fixtures. No network or model required."""
import json
import math
import sys
from pathlib import Path

OUT = Path(sys.argv[1])
OUT.mkdir(mode=0o700, parents=True, exist_ok=True)


def save(value):
    (OUT / (value["id"] + ".json")).write_text(json.dumps(value, ensure_ascii=False, indent=2))


def svg(body, view="0 0 420 470"):
    return f'<svg width="100%" height="100%" viewBox="{view}" xmlns="http://www.w3.org/2000/svg">{body}</svg>'


def paper():
    body = '<g stroke="#2b2521" stroke-width="3.4" stroke-linejoin="round" transform="translate(13 27)">'
    for i, color in enumerate(["#211e19", "#fff6df", "#fc7043"]):
        y = 182 - 74 * i
        body += f'<g transform="translate(0 {y})"><path d="M22 98 223 19 372 107 164 195 22 109Z" fill="#271f1d"/>'
        body += f'<path d="M22 98 223 12 372 98 164 185Z" fill="{color}"/>'
        if i == 2:
            body += '<g transform="matrix(.81 -.34 .76 .46 46 99)" fill="#fff8e7"><rect x="0" y="0" width="211" height="137" rx="9"/><path d="M0 24H211"/><circle cx="15" cy="12" r="4"/><circle cx="30" cy="12" r="4"/><path d="M20 46H104 M20 59H84 M20 71H91"/><rect x="20" y="91" width="60" height="22" rx="5" fill="#29231f"/><path d="M114 45h77v66h-77Z" fill="#ff7850"/><circle cx="153" cy="78" r="22" fill="#fff7e4"/></g>'
        body += '</g>'
    body += '<path d="M66 145V274 M324 137V278M166 217V306" stroke-dasharray="7 9" fill="none"/>'
    body += '<g transform="translate(224 234) rotate(-12)"><path d="M0 0 80 56 44 62 27 95Z" fill="#18191b" stroke-width="12"/><path d="M-3 -7 77 49 41 55 24 88Z" fill="white"/></g>'
    body += '<path d="M60 10l6 21 19 6-19 5-6 20-5-20-19-5 19-6ZM348 280l7 24 22 7-22 6-7 26-7-26-21-6 21-7Z" fill="#ff754a"/></g>'
    return svg(body)


def wire():
    body = '<g fill="none" stroke="#acec67" stroke-width="1.55">'
    for i in range(47):
        t=i/46
        x=58+300*t
        y=230-72*math.sin(t*math.pi*2)
        rx=43+21*math.cos(t*math.pi*2)
        ry=90+53*math.cos(t*math.pi*2)
        body+=f'<ellipse cx="{x}" cy="{y:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" transform="rotate({18-49*t:.1f} {x} {y:.1f})"/>'
    body+='</g><g fill="#acec67" font-family="monospace" font-size="17"><text x="24" y="35">01 / INPUT</text><text x="250" y="439">03 / OUTPUT</text></g>'
    return svg(body)


def sculpture():
    body = '<defs>'
    stops = [('#fff3e5','#ff8058','#d63f17'),('#ffffff','#c8b7fd','#6343dc'),('#bcceff','#5442e8','#261064')]
    for i,(a,b,c) in enumerate(stops):
        body += f'<radialGradient id="g{i}" cx="26%" cy="25%" r="75%"><stop stop-color="{a}"/><stop offset=".58" stop-color="{b}"/><stop offset="1" stop-color="{c}"/></radialGradient>'
    body += '</defs><g transform="rotate(-22 210 238)">'
    for i in range(3):
        center=326-i*97
        body += f'<rect x="61" y="{center-86}" width="300" height="176" rx="88" fill="url(#g{2-i})"/>'
    return svg(body+'</g><circle cx="323" cy="79" r="43" fill="url(#g2)"/><circle cx="64" cy="364" r="24" fill="url(#g0)"/>')


def hero(i):
    bg,ink,accent,button_text,font,spacing,radius=[
        ("#fff7e9","#29211d","#2b231f","#fff9ee","Georgia,serif","-.06em","50px"),
        ("#101916","#e6f5eb","#bcfa84","#101813","Arial,sans-serif","-.068em","5px"),
        ("#e9e5ff","#21184d","#5234d8","white","Arial,sans-serif","-.075em","40px")
    ][i]
    grid = "background-image:radial-gradient(#b8eec525 1.3px,transparent 1.3px);background-size:25px 25px;" if i==1 else ""
    style = f"""<style>
    body{{background:{bg};color:{ink};font:22px Arial;{grid}}}
    nav{{display:flex;line-height:1;align-items:center;gap:34px;margin:0 44px;padding:31px 0;border-bottom:1.7px solid {ink}33;font-size:20px}}
    b{{font:800 35px Arial;letter-spacing:-2px;margin-right:auto}}
    main{{display:grid;grid-template-columns:1.04fr 1fr;padding:0 24px 0 44px;align-items:center;height:500px}}
    h1{{font:{"normal" if i==0 else "bold"} 81px/.96 {font};letter-spacing:{spacing};margin:0;text-wrap:balance}}
    p{{font:24px/1.32 Arial;margin:24px 0 30px;letter-spacing:-.55px;max-width:365px}}
    strong{{display:inline-block;background:{accent};color:{button_text};font:600 22px Arial;letter-spacing:-.35px;border-radius:{radius};padding:19px 27px}}
    figure{{margin:0;height:453px;display:grid;align-items:center;justify-items:stretch}}
    </style>"""
    return style+'<nav><b>/// collaib</b>How it works <span>Examples</span> <span>GitHub ↗</span></nav><main><section>{{0}}<strong>{{2}} ↗</strong></section><figure>{{1}}</figure></main>'


homepage = {
    "id":"homepage","label":"Homepage","title":"How should we introduce collaib?",
    "context":"Three homepage concepts for the same product. Pick one or combine the headline, artwork and call to action.",
    "parts":["Copy","Artwork","Action"],"width":900,"height":610,"options":[]
}
for i,(name,benefit,cost,headline,sub,art,desc,action) in enumerate([
    ("Editorial","Puts the person making the decision first.","The workflow takes another click to explain.","AI builds.<br>You decide.","Stay in control of the choices that shape your software.",paper(),"Layered sketches","See how it works"),
    ("Technical","Shows developers exactly what they get.","Less approachable for people new to Codex.","One prompt.<br>Three paths.","Compare approaches in Codex before writing the final code.",wire(),"Wireframe study","Try in Codex"),
    ("Playful","Makes mixing ideas the main attraction.","The coding use case is less obvious.","Pick. Mix.<br>Make it.","Borrow the best parts of each idea and build your own version.",sculpture(),"Soft 3D forms","Explore examples")
]):
    homepage["options"].append({"name":name,"benefit":benefit,"cost":cost,
        "values":[headline.replace("<br>"," "),desc,action],"preview":hero(i),
        "slots":[f"<h1>{headline}</h1><p>{sub}</p>",art,action]})
save(homepage)


def flow(color, route, response, states):
    rows=""
    for i,(title,sub) in enumerate(states):
        y=203+143*i
        if i<2:
            rows+=f'<path d="M76 {y}v143" stroke="#c6d1de" stroke-width="4" stroke-dasharray="8 6"/>'
        rows+=f'<circle cx="76" cy="{y}" r="29" fill="{color}"/><text x="76" y="{y+9}" fill="white" font-size="27" text-anchor="middle">{i+1}</text>'
        rows+=f'<text x="133" y="{y-5}" font-weight="650" font-size="34">{title}</text><text x="133" y="{y+40}" font-size="28" fill="#4b5365">{sub}</text>'
    return svg(f'<rect width="900" height="610" fill="#f2f5f9"/><rect width="900" height="110" fill="#1c2531"/><g font-family="monospace" font-size="28"><text x="39" y="66" fill="white">{route}</text><text x="855" y="66" text-anchor="end" fill="#9aefc0">{response}</text></g><g font-family="Arial" fill="#212734">{rows}</g>',"0 0 900 610")


backend={"id":"exports","title":"What if someone closes the tab mid-export?","label":"Backend",
    "context":"API design exercise · A CSV takes 90 seconds. The gateway times out at 30 seconds. All three proposals use the existing worker.",
    "parts":["Job lifetime","Progress","Recovery"],"width":900,"height":610,"options":[]}
for name,benefit,cost,values,color,states in [
    ("Continue","The export finishes even after the user leaves.","Abandoned jobs still consume compute and storage.",["Finish in background","Poll the job URL","Reopen download history"],"#af552a",
     [("Queue the export","Return a job URL immediately."),("Tab closes at 15s","The worker continues writing the CSV."),("Return at 2 min","Download from the exports page.")]),
    ("Stop on idle","Cuts wasted work for abandoned exports.","A sleeping browser can end a wanted export.",["Expire a 45s lease","Progress with heartbeat","Restart from scratch"],"#207154",
     [("Start a renewable lease","The browser renews every 10 seconds."),("Tab closes at 15s","The worker stops when the lease expires."),("Return at 2 min","Restart the cancelled export.")]),
    ("Pause & resume","Preserves work without running indefinitely.","Needs a stable data snapshot and resumable chunks.",["Pause at a checkpoint","Stream completed chunks","Resume the saved job"],"#624dc1",
     [("Start a chunked job","Save a cursor after each block of rows."),("Tab closes at 15s","Pause at a checkpoint after disconnect."),("Return at 2 min","Resume from the last saved cursor.")])
]:
    backend["options"].append({"name":name,"benefit":benefit,"cost":cost,"values":values,
        "preview":flow(color,"POST /exports","202 Accepted",states)})
save(backend)

