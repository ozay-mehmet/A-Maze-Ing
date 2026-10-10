# Mazegen Modülü Dokümantasyonu

`mazegen`, Python 3.10+ için geliştirilmiş, bağımsız ve yeniden kullanılabilir bir labirent üretim ve çözüm kütüphanesidir. Hem tek bir çözüm yoluna sahip mükemmel (perfect) labirentler hem de Pac-Man tarzı döngülere sahip labirentler üretebilir.

---

## 1. Kurulum ve İçe Aktarma

Paket derlendikten sonra `.whl` veya `.tar.gz` dosyası üzerinden pip ile kurulabilir:

```bash
pip install mazegen-1.0.0-py3-none-any.whl
```

Python kodunda modülün içe aktarılması:

```python
from mazegen import MazeGenerator, MazeData, Direction, write_maze_to_file
```

---

## 2. MazeGenerator Başlatma ve Parametreler

`MazeGenerator` sınıfı aşağıdaki parametreleri alır:

| Parametre | Tip | Varsayılan | Açıklama |
| :--- | :--- | :--- | :--- |
| `width` | `int` | - | Labirent genişliği (hücre sayısı, en az 2). |
| `height` | `int` | - | Labirent yüksekliği (hücre sayısı, en az 2). |
| `entry` | `Tuple[int, int]` | - | Başlangıç hücresi `(satır, sütun)` koordinatları. |
| `exit` | `Tuple[int, int]` | - | Çıkış hücresi `(satır, sütun)` koordinatları. |
| `perfect` | `bool` | `False` | `True` ise tek yollu labirent; `False` ise döngülü Pac-Man tahtası. |
| `seed` | `Optional[int]` | `None` | Rastgelelik için tohum değeri (tekrarlanabilirlik sağlar). |

> **Önemli Boyut Kuralı:** `perfect=False` modunda labirent boyutu en az `2x3` veya `3x2` olmalıdır. `2x2` labirentlerde çoklu bağımsız döngü oluşturulamayacağı için `2x2` boyutu `perfect=False` durumunda `ValueError` hatası fırlatır.

---

## 3. Temel Kullanım Örneği

```python
from mazegen import MazeGenerator, write_maze_to_file
from pathlib import Path

# 1. Labirent üreticisini yapılandır
generator = MazeGenerator(
    width=20,
    height=15,
    entry=(0, 0),        # satır 0, sütun 0
    exit=(14, 19),       # satır 14, sütun 19
    perfect=False,       # Pac-Man tarzı döngülü tahta
    seed=42              # Tekrarlanabilir seed
)

# 2. Labirenti oluştur ve çöz
maze_data = generator.generate()

# 3. Sonuç bilgilerini yazdır
print(f"Labirent Boyutu: {maze_data.width}x{maze_data.height}")
print(f"En Kısa Yol: {maze_data.shortest_path}")
print(f"Yol Uzunluğu: {len(maze_data.shortest_path)} adım")

# 4. Dosyaya kaydet
write_maze_to_file(maze_data, Path("maze.txt"))
```

---

## 4. Üretilen Labirent Yapısına ve Çözüme Erişim

`generator.generate()` çağrısı bir `MazeData` nesnesi döndürür. Bu nesne üzerinden aşağıdaki verilere erişebilirsiniz:

- `maze_data.grid`: `List[List[int]]` formatında 2 boyutlu hücre matrisi. Her hücrenin duvar durumu 4 bitlik bitmask ile tutulur.
- `maze_data.shortest_path`: Girişten çıkışa giden en kısa yol harfleri (`"N"`, `"E"`, `"S"`, `"W"`).
- `maze_data.pattern_42_cells`: Merkezde oluşturulan '42' logosunu oluşturan kapalı hücrelerin kümesi (`Set[Tuple[int, int]]`).
- `maze_data.hex_lines()`: Subject formatına uygun heksadesimal satır dizileri listesi.
- `maze_data.footer_lines()`: Giriş, çıkış ve en kısa yol koordinat/yön satırları.

### Duvar Bitmask Yapısı

Her hücrenin duvarları 4 yönlü bitmask ile kodlanır:
- **Bit 0 (1)**: Kuzey (North)
- **Bit 1 (2)**: Doğu (East)
- **Bit 2 (4)**: Güney (South)
- **Bit 3 (8)**: Batı (West)

Bitin `1` olması duvarın kapalı olduğunu, `0` olması ise koridorun açık olduğunu gösterir. Örneğin:
- `15 (0xF)`: Dört tarafı da kapalı hücre (örn. '42' deseni hücreleri).
- `3 (0x3)`: Kuzey ve Doğu kapalı, Güney ve Batı açık.

---

## 5. Algoritma ve Çalışma Mantığı

`MazeGenerator` aşağıdaki adımları sırasıyla uygular:

1. **'42' Deseni Kontrolü ve Yerleşimi:**
   - Labirent merkezine `7x5` boyutundaki '42' deseni yerleştirilir.
   - Labirent boyutu deseni alacak büyüklükte değilse veya giriş/çıkış desen üzerine denk gelirse, desen güvenle atlanır ve konsola bilgilendirme mesajı basılır.
   - Kalan açık hücrelerin tam bağlılığı BFS ile doğrulanır.

2. **DFS (Recursive Backtracker) ile Temel Ağaç (Spanning Tree):**
   - Giriş noktasından başlanarak rastgele yönlerde derinlik öncelikli arama yapılır.
   - Tüm erişilebilir hücreler döngüsüz, tek bir yol ağıyla birbirine bağlanır.

3. **Pac-Man Modu İşlemleri (`perfect=False`):**
   - **Açık Köşeler ve Merkez:** Dört köşe ve merkez hücrelerin duvarları açılarak oyuncu başlangıcı ve hayalet bölgeleri için serbest koridorlar oluşturulur.
   - **Ölü Noktaların Kaldırılması:** Çıkmaz sokaklar (3 veya 4 duvarı kapalı hücreler) tespit edilir ve komşu hücrelerle aralarındaki duvarlar kaldırılarak alternatif kaçış döngüleri açılır.
   - **3x3 Açık Alan Önleme:** Hiçbir duvar açma işlemi 3x3 veya daha büyük açık meydanlar oluşturmayacak şekilde filtrelenir.

4. **BFS (Genişlik Öncelikli Arama) En Kısa Yol Çözücüsü:**
   - Giriş koordinatından çıkış koordinatına duvarları takip ederek en kısa yol bulunur.
   - Ebeveyn izleme tablosu ile yönler `"N"`, `"E"`, `"S"`, `"W"` olarak birleştirilir.
