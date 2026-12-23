using UnityEngine;

namespace Frunze
{
    /// <summary>Blender meshes with their editable local pivots in metres.</summary>
    public sealed class MeshCatalog : ScriptableObject
    {
        [System.Serializable] public struct Part
        {
            public string key;
            public Vector3 anchor;
            public Mesh mesh;
        }
        public Part[] entries;

        public Mesh Get(string key)
        {
            foreach (var entry in entries) if (entry.key == key) return entry.mesh;
            throw new System.Collections.Generic.KeyNotFoundException(key);
        }
    }
}
