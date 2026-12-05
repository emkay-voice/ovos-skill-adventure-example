# The elves' workshop – made with Emkay Blocks (https://blocks.emkay.ai).
# The blocks are in blocks.json in the repository; open it in Emkay Blocks to change them.
from ovos_bus_client.message import Message
from pathlib import Path
import base64
import json
import mimetypes
from ovos_workshop.skills import OVOSSkill


def _adventure_picture(name, square):
    """One of the skill's own pictures (media/) as SVG: an SVG as it is, a photo or a drawing inside one."""
    path = Path(__file__).parent / "media" / f"{name}.b64"
    if not path.exists():
        return None
    data = "".join(path.read_text().split())
    kind = mimetypes.guess_type(name)[0] or "image/png"
    if kind == "image/svg+xml":
        return base64.b64decode(data).decode("utf-8")
    w, h = (100, 100) if square else (800, 500)
    fit = "meet" if square else "slice"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {w} {h}">'
            f'<image width="{w}" height="{h}" preserveAspectRatio="xMidYMid {fit}" '
            f'href="data:{kind};base64,{data}" xlink:href="data:{kind};base64,{data}"/></svg>')


class TheElvesWorkshopSkill(OVOSSkill):
    def initialize(self):
        self.add_event("ovos.adventure.discover", self._adventure_register)
        self._adventure_register()

    def _adventure_register(self, message=None):
        """Hand the adventure to the adventure skill (ovos-skill-adventure), which plays it."""
        folder = Path(__file__).parent
        adventure = json.loads((folder / "adventure.json").read_text(encoding="utf-8"))
        texts = {d.name: json.loads((d / "adventure.json").read_text(encoding="utf-8"))
                 for d in (folder / "locale").iterdir() if (d / "adventure.json").exists()}
        pictures = {}
        for room in adventure["rooms"].values():
            if room.get("picture"):
                pictures[room["picture"]] = _adventure_picture(room["picture"], False)
        for item in adventure["items"].values():
            if item.get("picture"):
                pictures[item["picture"]] = _adventure_picture(item["picture"], True)
        self.bus.emit(Message("ovos.adventure.register", {
            "id": self.skill_id, "adventure": adventure, "texts": texts,
            "pictures": {name: svg for name, svg in pictures.items() if svg}}))

    def shutdown(self, message=None):
        """Its adventure goes when the skill does."""
        self.bus.emit(Message("ovos.adventure.unregister", {"id": self.skill_id}))
        super().shutdown()
