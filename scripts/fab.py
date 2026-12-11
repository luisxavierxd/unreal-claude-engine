"""Search and install Fab content into the running editor through the MCP FabToolset.

    python fab.py search "meadow grass" "wildflowers"      # free listings
    python fab.py install <listingId> "<words that find it>"
    python fab.py signin                                   # opens Epic sign-in in the browser

Installing needs a signed-in Fab session (search does not). Megascans glTF listings answer
"choose-file": this picks the *_ue_high zip. Imports are asynchronous: poll the Content Browser
(EditorAssetLibrary.list_assets) before using the assets.
"""
import sys
from ue_mcp import init, call

TS = "FabToolset.FabToolset"


def search(q):
    return call(TS, "SearchFabListings", {"keywords": q, "bFreeOnly": True}).get("results", [])


if __name__ == "__main__":
    init()
    if sys.argv[1] == "search":
        for q in sys.argv[2:]:
            print("==", q)
            for x in search(q)[:8]:
                print(" ", x["title"], "|", x.get("seller"), "|", x["listingId"], "|",
                      [o["assetFormat"] for o in x.get("installOptions", [])])
    elif sys.argv[1] == "signin":
        print(call(TS, "FabSignIn"))
    elif sys.argv[1] == "install":
        lid, q = sys.argv[2], sys.argv[3]
        x = next(x for x in search(q) if x["listingId"] == lid)
        opts = x["installOptions"]
        o = next((o for o in opts if o.get("assetFormat") == "unreal-engine"), opts[0])
        args = {"listingId": lid, "title": x["title"],
                **{k: v for k, v in o.items() if k in ("assetFormat", "engineVersion", "distributionMethod")}}
        r = call(TS, "InstallFabListing", args)
        if isinstance(r, dict) and r.get("status") == "choose-file":
            f = [f for f in r["files"] if "ue_high" in f["fileName"]] or r["files"]
            r = call(TS, "InstallFabListing", {**args, "fileId": f[0]["fileId"]})
        print(r)
