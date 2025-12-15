from typing import List, Dict, Any

def get_statistics(data: List[dict]) -> Dict[str, Any]:
    """Hitung statistik dari data mahasiswa."""
    if not data:
        return {
            "total_mahasiswa": 0,
            "rata_rata_ipk": 0,
            "ipk_tertinggi": 0,
            "ipk_terendah": 0,
            "ipk_range_distribution": {},
            "ipk_trend": {}
        }
    
    total = len(data)
    ipks = [m.get("ipk") for m in data if isinstance(m.get("ipk"), (int, float))]
    
    # Statistik IPK
    rata_rata_ipk = sum(ipks) / len(ipks) if ipks else 0
    ipk_tertinggi = max(ipks) if ipks else 0
    ipk_terendah = min(ipks) if ipks else 0
    
    # Distribusi Range IPK
    ipk_range_dist = {
        "0.00 - 1.99": 0,
        "2.00 - 2.99": 0,
        "3.00 - 3.49": 0,
        "3.50 - 4.00": 0
    }
    for ipk in ipks:
        if ipk < 2.00:
            ipk_range_dist["0.00 - 1.99"] += 1
        elif ipk < 3.00:
            ipk_range_dist["2.00 - 2.99"] += 1
        elif ipk < 3.50:
            ipk_range_dist["3.00 - 3.49"] += 1
        else:
            ipk_range_dist["3.50 - 4.00"] += 1
    
    # Tren IPK - Rata-rata IPK per batch 3 mahasiswa
    ipk_trend = _get_ipk_trend(data)
    
    return {
        "total_mahasiswa": total,
        "rata_rata_ipk": round(rata_rata_ipk, 2),
        "ipk_tertinggi": round(ipk_tertinggi, 2),
        "ipk_terendah": round(ipk_terendah, 2),
        "ipk_range_distribution": ipk_range_dist,
        "ipk_trend": ipk_trend
    }


def _get_ipk_trend(data: List[dict]) -> Dict[str, Any]:
    """Hitung tren rata-rata IPK per batch mahasiswa."""
    batch_size = 3
    trend_labels = []
    trend_values = []
    
    for i in range(0, len(data), batch_size):
        batch = data[i:i+batch_size]
        batch_ipks = [m.get("ipk") for m in batch if isinstance(m.get("ipk"), (int, float))]
        
        if batch_ipks:
            avg_ipk = round(sum(batch_ipks) / len(batch_ipks), 2)
            batch_num = (i // batch_size) + 1
            trend_labels.append(f"Batch {batch_num}")
            trend_values.append(avg_ipk)
    
    return {
        "labels": trend_labels,
        "values": trend_values
    }
