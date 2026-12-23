using System.IO;
using UnityEditor.AssetImporters;
using UnityEngine;

namespace Frunze.Editor
{
    [ScriptedImporter(2, "frlayers")]
    public sealed class MaterialLayerImporter : ScriptedImporter
    {
        public override void OnImportAsset(AssetImportContext ctx)
        {
            using var input = new BinaryReader(File.OpenRead(ctx.assetPath));
            if(input.ReadInt32()!=1) throw new InvalidDataException("Unknown surface layer format");
            int count = input.ReadInt32();
            if(count<1 || count>256) throw new InvalidDataException("Invalid layer count");
            Texture2DArray array = null;
            for(int k=0; k<count; k++)
            {
                int len = input.ReadInt32();
                if(len<1 || len>67108864) throw new InvalidDataException("Invalid surface layer");
                var source = new Texture2D(2,2,TextureFormat.RGBA32,false,true);
                try
                {
                    if(!ImageConversion.LoadImage(source,input.ReadBytes(len))) throw new InvalidDataException("Cannot decode layer "+k);
                    if(array==null)
                    {
                        // Window views use four small faces per station.
                        // Keep the larger surface collections under the original cap.
                        if(count>32 && (source.width>192 || source.height>192))
                            throw new InvalidDataException("Excessive reflection layer dimensions");
                        array = new Texture2DArray(source.width,source.height,count,TextureFormat.RGBA32,true,true);
                        array.name = Path.GetFileNameWithoutExtension(ctx.assetPath);
                        array.filterMode = FilterMode.Trilinear;
                        array.wrapMode = TextureWrapMode.Repeat;
                        array.anisoLevel = 6;
                    }
                    if(array.width!=source.width || array.height!=source.height)
                        throw new InvalidDataException("Inconsistent layer dimensions at "+k);
                    // Browser texture array coordinates start at the top left.
                    var pixels = source.GetPixels32();
                    for(int y=0; y<source.height/2; y++)
                        for(int x=0; x<source.width; x++) {
                            int a = y*source.width+x, b=(source.height-1-y)*source.width+x;
                            Color32 c=pixels[a]; pixels[a]=pixels[b]; pixels[b]=c;
                        }
                    array.SetPixels32(pixels,k,0);
                }
                finally { Object.DestroyImmediate(source); }
            }
            if (input.BaseStream.Position!=input.BaseStream.Length)
                throw new InvalidDataException("Extra bytes at end of layer packet");
            array.Apply(true, false);
            ctx.AddObjectToAsset("layers",array);
            ctx.SetMainObject(array);
        }
    }
}
