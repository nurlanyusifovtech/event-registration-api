# Event Registration REST API

Tədbirlərin yaradılması və iştirakçıların qeydiyyatı üçün **FastAPI** və **SQLite** (`SQLAlchemy`) əsasında hazırlanmış REST API.

## Layihənin işə salınması

1. Repozitoriyanı klonlayın və qovluğa keçin:
   ```bash
   git clone <GITHUB_REPO_URL>
   cd event-registration-api


elave suallar: 
1. İki nəfər tədbirin son boş yerinə eyni anda qeydiyyatdan keçməyə çalışarsa, nə baş verər? Yazdığınız kod bu vəziyyətdə necə işləyir?
Əgər paralel sorğular sinxronlaşdırılmasa, hər iki axın (thread/request) cari qeydiyyat sayını (count) eyni anda oxuyub count < capacity şərtini doğru sayaraq yarış vəziyyəti (race condition) yarada və tutumu aşa bilər. Yazdığım kodda bu problem BEGIN IMMEDIATE yazı tranzaksiyası ilə kritik bölmənin (critical section) ardıcıllandırılması və UniqueConstraint("event_id", "email") indeksi ilə həll olunur. Birinci tranzaksiya sonuncu qeydi yazıb commit etdikdə verilənlər bazasının vəziyyəti yenilənir və kilid buraxılır. İkinci tranzaksiya davam etdikdə artıq dolu tutumu (və ya təkrar e-poçt xətasını) görür və 409 Conflict qaytararaq artıq qeydiyyatın qarşısını alır.

2. Tutaq ki, tədbir 100 000 nəfərlikdir və qeydiyyat açılan kimi bütün iştirakçılar bir dəqiqə ərzində qeydiyyatdan keçməyə çalışırlar. Sisteminizdə ilk olaraq hansı problem yarana bilər və bu problemi necə həll edərdiniz?
Bir dəqiqə ərzində 100 000 sorğu gəldikdə ilk olaraq yazı kilidlərində növbə yığılması (write lock contention) və hər sorğuda COUNT(*) (O(N) skan və ya indeks üzərindən sayma) əməliyyatının yaratdığı verilənlər bazası yüklənməsi problem yaradar. Alqoritmik və struktur baxımından boş yer yoxlamasını O(1) vaxtda aparmaq üçün events cədvəlində atomik sayğac (registered_count) saxlamaq və ya yaddaşda (Redis) atomik DECR/INCR əməliyyatlarından istifadə etmək olar. Təkrar e-poçt yoxlamasını sürətləndirmək üçün (event_id, email) üzərində O(log N) axtarış verən B-tree unikal indeksi saxlanılır, pik yüklənmədə isə sorğular növbəyə (queue) salınıb worker-lər tərəfindən ardıcıl emal edilir. Beləliklə, həm race condition aradan qalxır, həm də sistem yüksək trafik altında stabil qalır.

Cavabları README.md-yə əlavə etdikdən sonra dəyişikliyi GitHub-a göndərmək üçün terminalda bu üç əmri yazmağınız kifayətdir: