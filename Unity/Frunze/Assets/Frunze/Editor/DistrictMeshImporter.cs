using System;
using System.Collections.Generic;
using System.IO;
using System.IO.Compression;
using System.Text;
using UnityEditor.AssetImporters;
using UnityEngine;
using UnityEngine.Rendering;

namespace Frunze.Editor
{
    // One imported asset per Blender catalog. Each mesh has a stable subasset
    // identifier independent of array indices and of the district's extent.
    [ScriptedImporter(2, "frmesh")]
    public sealed class DistrictMeshImporter : ScriptedImporter
    {
        static byte[] Read(BinaryReader r, int size)
        {
            var bytes = r.ReadBytes(size);
            if (bytes.Length != size) throw new InvalidDataException("Incomplete district geometry");
            return bytes;
        }

        public override void OnImportAsset(AssetImportContext ctx)
        {
            var set = ScriptableObject.CreateInstance<MeshCatalog>();
            set.name = Path.GetFileNameWithoutExtension(ctx.assetPath);
            var glass = GlassAssignments.Read(ctx,set.name);
            var parts = new List<MeshCatalog.Part>();
            using var file = File.OpenRead(ctx.assetPath);
            using var zip = new GZipStream(file, CompressionMode.Decompress);
            using var r = new BinaryReader(zip);
            while (true)
            {
                var header = r.ReadBytes(12);
                if (header.Length == 0) break;
                int len = BitConverter.ToInt32(header, 0), n = BitConverter.ToInt32(header, 4), count = BitConverter.ToInt32(header, 8);
                if (len < 1 || len > 512 || n <= 0 || n > 10000000 || count <= 0 || count % 3 != 0 || count > 30000000)
                    throw new InvalidDataException("Invalid mesh packet");
                string key = Encoding.UTF8.GetString(Read(r, len));
                var raw = new float[n*3];
                Buffer.BlockCopy(Read(r, n*12), 0, raw, 0, n*12);
                var v = new Vector3[n];
                var uv = new Vector2[n];
                var colors = new Color32[n];
                var normal = new Vector3[n];
                var indices = new int[count];
                var bounds = new Bounds(new Vector3(raw[0],raw[2],raw[1]), Vector3.zero);
                for (int i=0; i<n; i++)
                {
                    v[i] = new Vector3(raw[i*3],raw[i*3+2],raw[i*3+1]);
                    bounds.Encapsulate(v[i]);
                }
                // Keep the Blender origin for furniture, articulated people and vehicles.
                var pivot = set.name=="Street" ? Vector3.zero : new Vector3(bounds.center.x,bounds.min.y,bounds.center.z);
                Buffer.BlockCopy(Read(r,n*8),0,raw,0,n*8);
                var tint = Read(r,n*4);
                var direction = Read(r,n*3);
                for (int i=0; i<n; i++)
                {
                    v[i] -= pivot;
                    uv[i] = new Vector2(raw[i*2], raw[i*2+1]);
                    colors[i] = new Color32(tint[4*i],tint[4*i+1],tint[4*i+2],tint[4*i+3]);
                    normal[i] = new Vector3((sbyte)direction[3*i], (sbyte)direction[3*i+2], (sbyte)direction[3*i+1]).normalized;
                    if(normal[i].sqrMagnitude < .1f) normal[i] = Vector3.up;
                }
                glass?.Apply(key,colors);
                Buffer.BlockCopy(Read(r,count*4),0,indices,0,count*4);
                // Y/Z exchange reverses handedness.
                for (int i=0; i<count; i+=3)
                {
                    int a = indices[i]; indices[i] = indices[i+2]; indices[i+2] = a;
                }
                var mesh = new Mesh { name = key, indexFormat = n>65535 ? IndexFormat.UInt32 : IndexFormat.UInt16 };
                mesh.vertices = v; mesh.uv = uv; mesh.colors32 = colors; mesh.normals = normal;
                mesh.SetIndices(indices, MeshTopology.Triangles, 0, true);
                if (key.StartsWith("Tree") || key.StartsWith("Grove") || key.StartsWith("Walker"))
                {
                    var b = mesh.bounds;
                    b.Expand(key.StartsWith("Walker") ? 1.2f : .25f);
                    mesh.bounds = b;
                }
                ctx.AddObjectToAsset(key,mesh);
                parts.Add(new MeshCatalog.Part {key=key,anchor=pivot,mesh=mesh});
            }
            set.entries = parts.ToArray();
            ctx.AddObjectToAsset("index",set);
            ctx.SetMainObject(set);
        }
    }
}
