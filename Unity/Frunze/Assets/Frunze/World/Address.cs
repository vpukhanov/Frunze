using UnityEngine;

namespace Frunze
{
    /// <summary>Stable map identity for scene selection and future gameplay.</summary>
    [DisallowMultipleComponent, RequireComponent(typeof(MeshFilter),typeof(MeshRenderer))]
    public sealed class Address : MonoBehaviour
    {
        public int wayId;
        public string address;
        public int levels;
        public bool detailed;
        public string Source => "https://www.openstreetmap.org/way/"+wayId;
    }
}
