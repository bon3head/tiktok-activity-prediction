import zipfile, io, json, collections
X="/home/hatch/workspace/tiktok-har-re/tiktok-47-9-3.xapk"
out={"splits":[],"so":[],"assets_modelish":[],"other_top":[]}
with zipfile.ZipFile(X) as z:
    for info in z.infolist():
        name=info.filename
        if name.endswith(".apk"):
            out["splits"].append({"name":name,"size":info.file_size,"compressed":info.compress_size})
            data=z.read(name)
            with zipfile.ZipFile(io.BytesIO(data)) as a:
                for ai in a.infolist():
                    n=ai.filename
                    if n.endswith(".so"):
                        out["so"].append({"split":name,"path":n,"size":ai.file_size})
                    elif n.startswith("assets/") and any(n.lower().endswith(e) for e in (".model",".tflite",".onnx",".bin",".param",".pt",".pth",".mnn",".ncnn",".engine",".weights",".caffemodel",".pb",".zip")):
                        out["assets_modelish"].append({"split":name,"path":n,"size":ai.file_size})
            del data
        else:
            out["other_top"].append({"name":name,"size":info.file_size})
print("splits",len(out["splits"]))
for s in out["splits"]: print(s)
print("so count",len(out["so"]),"total MB",round(sum(x["size"] for x in out["so"])/1e6,1))
arch=collections.Counter(x["path"].split("/")[1] if "/" in x["path"] else "?" for x in out["so"])
print("arch",arch)
print("modelish assets",len(out["assets_modelish"]))
json.dump(out,open("/home/hatch/workspace/tiktok-har-re/findings/native-lane/inventory.json","w"),indent=1)
for x in sorted(out["so"],key=lambda y:-y["size"])[:40]: print(x["size"],x["split"],x["path"])
