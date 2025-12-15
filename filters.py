from typing import List, Dict, Any

def filter_data(data: List[dict], filters: Dict[str, Any]) -> List[dict]:
    """Filter data mahasiswa berdasarkan kriteria yang diberikan."""
    result = data[:]
    
    # Filter berdasarkan nama
    if filters.get("nama"):
        nama_lower = filters["nama"].lower()
        result = [m for m in result if nama_lower in m.get("nama", "").lower()]
    
    # Filter berdasarkan NIM
    if filters.get("nim"):
        nim_filter = filters["nim"].strip()
        result = [m for m in result if nim_filter in m.get("nim", "")]
    
    # Filter berdasarkan kelas
    if filters.get("kelas") and filters["kelas"] != "all":
        result = [m for m in result if m.get("kelas") == filters["kelas"]]
    
    # Filter berdasarkan jurusan
    if filters.get("jurusan") and filters["jurusan"] != "all":
        result = [m for m in result if m.get("jurusan") == filters["jurusan"]]
    
    # Filter berdasarkan range IPK
    if filters.get("ipk_min") or filters.get("ipk_max"):
        ipk_min = float(filters.get("ipk_min", 0)) if filters.get("ipk_min") else 0
        ipk_max = float(filters.get("ipk_max", 4.0)) if filters.get("ipk_max") else 4.0
        result = [m for m in result if isinstance(m.get("ipk"), (int, float)) and ipk_min <= m.get("ipk") <= ipk_max]
    
    return result


def get_unique_values(data: List[dict], field: str) -> List[str]:
    """Ambil nilai unik dari field tertentu untuk dropdown filter."""
    values = set()
    for m in data:
        val = m.get(field, "")
        if val and val not in values:
            values.add(str(val))
    return sorted(list(values))
