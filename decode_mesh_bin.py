import sys
import os
import io
import UnityPy
from UnityPy.files import SerializedFile

def process_bins(base_dir=None):
    if base_dir is None:
        base_dir = os.path.join(os.getcwd(), 'Extracted_Assets')
    if not os.path.exists(base_dir):
        print(f"Error: Target directory missing at {base_dir}")
        return
        
    bin_files = [f for f in os.listdir(base_dir) if f.endswith(".bin")]
    if not bin_files:
        print(f"No .bin files sequentially found in {base_dir}")
        return
        
    print(f"Found {len(bin_files)} .bin files. Beginning Unity environment sweeps...\n")
    
    extracted_meshes = []
    
    for bin_file in bin_files:
        bin_path = os.path.join(base_dir, bin_file)
        print(f"Processing Array Chunk: {bin_file} ({os.path.getsize(bin_path)} bytes)")
        
        with open(bin_path, "rb") as f:
            data = f.read()
            
        mesh_data_str = None
            
        # 1. UnityPy Standard Load Sequence
        try:
            env = UnityPy.load(data)
            for obj in env.objects:
                if obj.type.value == 43:
                    mesh = obj.read()
                    if hasattr(mesh, "export"):
                        mesh_data_str = str(mesh.export())
                        print(" -> SUCCESS: Identified pure ClassID 43 geometry mesh vectors natively!")
                        break
        except Exception:
            pass
            
        # 2. Fake Header / SerializedFile Override (Target: C:S Unity Base 2019.4.12f1)
        if not mesh_data_str:
            print(" -> Standard asset map load failed or zero meshes generated. Forcing fake SerializedFile wrapper header matching Unity 2019.4.12f1...")
            try:
                env = UnityPy.Environment()
                # Dynamically spoof the Unity instance version string explicitly requested!
                env.globals.unity_version = "2019.4.12f1"
                
                sf = SerializedFile(io.BytesIO(data), env)
                for obj in sf.objects.values():
                    if obj.type.value == 43:
                        mesh = obj.read()
                        if hasattr(mesh, "export"):
                            mesh_data_str = str(mesh.export())
                            print(" -> SUCCESS: Identified pure ClassID 43 geometry mapping inside Serialized constraint override!")
                            break
            except Exception as e:
                print(f" -> Architecture override explicitly failed: {e}")
                
        if mesh_data_str:
            extracted_meshes.append((len(data), mesh_data_str, bin_file))
            print(" -> 3D Data structure mapped perfectly to memory.")
        else:
            print(" -> Chunk discarded: No explicit Geometry Mesh arrays localized in this byte offset.")
            
        print("-" * 50)
            
    # Output File Routing and Sorting
    if not extracted_meshes:
        print("\nFAILURE: No explicit pure meshes extracted across the entire sequence mapped.")
        return
        
    # Sort descending strictly by physical uncompressed payload file structure size bounds locally
    extracted_meshes.sort(key=lambda x: x[0], reverse=True)
    
    print(f"\nTotal Exportable Mesh Arrays Discovered: {len(extracted_meshes)}\n")
    
    for idx, (size, mesh_data_str, original_bin) in enumerate(extracted_meshes):
        if idx == 0:
            name = "House_HighRes.obj"
        elif idx == 1:
            name = "House_LOD.obj"
        else:
            name = f"House_SubMesh_{idx}.obj"
            
        out_path = os.path.join(base_dir, name)
        with open(out_path, "wt", encoding="utf8", newline="") as out_f:
            out_f.write(mesh_data_str)
            out_f.flush()
            os.fsync(out_f.fileno())
            
        print(f" -> [Wrote: {size} bytes] [{original_bin}] dynamically re-mapped strictly as -> {name}")

    print("\n[!] OPERATION COMPLETE [!]")
    print("Your geometries are now strictly converted into exact .obj physical boundaries.")
    print("Remember to VERTICALLY FLIP the accompanying .png textures mapped visually!")

if __name__ == "__main__":
    custom_dir = sys.argv[1] if len(sys.argv) > 1 else None
    process_bins(custom_dir)