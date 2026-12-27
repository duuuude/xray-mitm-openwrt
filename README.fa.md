# Xray MITM Domain Fronting برای OpenWrt

**نسخه:** `v0.4.10` · **راهنما:** [English](README.md) | فارسی · **پروژه:** [فهرست تغییرات](CHANGELOG.md) | [راهنمای مشارکت](CONTRIBUTING.md)

این پروژه سرویس مستقل Xray MITM-DomainFronting، داشبورد LuCI و مسیریابی اختیاری PassWall2 را برای روترهای رسمی OpenWrt 25.12 که از APK استفاده می‌کنند فراهم می‌کند.

برای بیشتر کاربران:

1. با یک دستور نصب یا به‌روزرسانی کنید.
2. در LuCI به **Services → MITM Domain Fronting** بروید.
3. در بخش **Basic** گزینه **Set up automatically** را انتخاب کنید.
4. گواهی عمومی را دانلود و مورد اعتماد کنید.
5. VPN موجود را انتخاب و مسیریابی پیشنهادی را بررسی کنید.
6. مسیریابی را اعمال و **Run check** را اجرا کنید.

## نمای کلی داشبورد

![نمای کلی داشبورد MITM Domain Fronting](docs/images/dashboard-overview.jpg)

> [!CAUTION]
> نرم‌افزار MITM می‌تواند ترافیک HTTPS دستگاه‌هایی را که به گواهی آن اعتماد دارند رمزگشایی کند. فقط در شبکه و دستگاه‌هایی استفاده کنید که مالک آن‌ها هستید یا اجازه مدیریتشان را دارید. فقط `mycert.crt` را روی کلاینت نصب کنید. `mycert.key` باید روی روتر و در نسخه‌های پشتیبان محافظت‌شده باقی بماند.

## نیازمندی‌ها

- OpenWrt رسمی سری 25.12.x همراه با `apk` و LuCI. feed عمومی روی نسخه 25.12.5 ساخته و آزمایش می‌شود؛ نسخه‌های رسمی دیگر از سری 25.12 باید همان قابلیت‌های لازم APK را فراهم کنند.
- دسترسی روتر به GitHub و GitHub Pages.
- PassWall2 برای مسیریابی خودکار؛ خود سرویس MITM به PassWall2 نیاز ندارد.
- یک پروفایل shunt فعال و یک VPN سالم در PassWall2 برای سرویس‌هایی که باید از VPN عبور کنند.

## سازگاری

- OpenWrt رسمی 25.12.x با بسته‌های APK: `xray-mitm` و `luci-app-xray-mitm`.
- سخت‌افزار آزمایش‌شده: ASUS TUF-AX4200. سخت‌افزارهای دیگر ممکن است کار کنند، اما در فهرست آزمایش‌شده نیستند.

## نصب یا به‌روزرسانی

همین دستور برای نصب اولیه و به‌روزرسانی‌های بعدی استفاده می‌شود. اگر آدرس روتر متفاوت است، `192.168.1.1` را تغییر دهید.

این دستورها صحت نصب‌کنندهٔ v0.4.10 را بررسی می‌کنند. نصب‌کننده از مخزن امضاشدهٔ پروژه استفاده می‌کند و فقط در صورت نیاز به وابستگی‌ها، مخازن رسمی OpenWrt را بررسی می‌کند. اگر مقدار SHA-256 مطابقت نداشت، نصب را متوقف و دستور منتشرشده را بررسی کنید. هرگز مرحلهٔ تأیید صحت را حذف نکنید.

روتر ابتدا از `curl` استفاده می‌کند. اگر این ابزار نصب نباشد یا دانلود ناموفق باشد، روتر فایل ناقص را حذف می‌کند و همان نشانی را با `wget` امتحان می‌کند. اگر مقدار SHA-256 مطابقت نداشته باشد، نصب بلافاصله متوقف می‌شود.

**macOS / Linux (Terminal)**

```sh
ssh root@192.168.1.1 '(d=$(mktemp -d /tmp/xray-bootstrap.XXXXXX) || exit 1; cd $d || exit 1; u=https://github.com/duuuude/xray-mitm-openwrt/releases/download/v0.4.10/install.sh; ({ curl -q -fsSL --proto =https --proto-redir =https --max-time 90 -o install.sh $u || { rm -f install.sh && wget -T 30 -O install.sh $u; }; } && { test x$(sha256sum install.sh | cut -c1-64) = x74d8cf0d646f3eae1d7ec4336b9f758f0fb88fb1cbbca629421b6509a355095a || { echo Installer checksum mismatch >&2; exit 1; }; } && sh install.sh); rc=$?; rm -f install.sh; cd /; rmdir $d; exit $rc)'
```

**Windows (PowerShell)**

```powershell
ssh.exe root@192.168.1.1 '(d=$(mktemp -d /tmp/xray-bootstrap.XXXXXX) || exit 1; cd $d || exit 1; u=https://github.com/duuuude/xray-mitm-openwrt/releases/download/v0.4.10/install.sh; ({ curl -q -fsSL --proto =https --proto-redir =https --max-time 90 -o install.sh $u || { rm -f install.sh && wget -T 30 -O install.sh $u; }; } && { test x$(sha256sum install.sh | cut -c1-64) = x74d8cf0d646f3eae1d7ec4336b9f758f0fb88fb1cbbca629421b6509a355095a || { echo Installer checksum mismatch >&2; exit 1; }; } && sh install.sh); rc=$?; rm -f install.sh; cd /; rmdir $d; exit $rc)'
```

اگر از قبل داخل SSH روتر هستید:

**ROUTER:**

```sh
(d=$(mktemp -d /tmp/xray-bootstrap.XXXXXX) || exit 1; cd $d || exit 1; u=https://github.com/duuuude/xray-mitm-openwrt/releases/download/v0.4.10/install.sh; ({ curl -q -fsSL --proto =https --proto-redir =https --max-time 90 -o install.sh $u || { rm -f install.sh && wget -T 30 -O install.sh $u; }; } && { test x$(sha256sum install.sh | cut -c1-64) = x74d8cf0d646f3eae1d7ec4336b9f758f0fb88fb1cbbca629421b6509a355095a || { echo Installer checksum mismatch >&2; exit 1; }; } && sh install.sh); rc=$?; rm -f install.sh; cd /; rmdir $d; exit $rc)
```

نصب‌کننده نسخه OpenWrt و package manager را شناسایی می‌کند، checksum نصب‌کننده و feed امضاشده را بررسی می‌کند، نسخه پشتیبان محافظت‌شده می‌سازد و فقط بسته‌های پروژه را نصب یا به‌روزرسانی می‌کند. فقط سه نسخه پشتیبان جدید پروژه نگه داشته می‌شوند و فایل‌های نامرتبط در پوشه پشتیبان دست‌نخورده می‌مانند. PassWall2 نصب نمی‌شود، گواهی ساخته نمی‌شود، MITM روشن نمی‌شود و مسیریابی تغییر نمی‌کند.

SHA-256 ثابت نصب‌کننده این است: `74d8cf0d646f3eae1d7ec4336b9f758f0fb88fb1cbbca629421b6509a355095a`.

بعد از پایان، LuCI را با **HTTPS** در مسیر **Services → MITM Domain Fronting** باز کنید.

## راه‌اندازی اولیه

این روند برای نصب تازه است. به‌روزرسانی تنظیمات، گواهی فعال، وضعیت سرویس و مسیریابی PassWall2 را حفظ می‌کند؛ فقط اگر LuCI چیزی را ناقص اعلام کرد راه‌اندازی را تکرار کنید.

### ۱. آماده‌سازی روتر

در **Basic → Setup** گزینه **Set up automatically** را انتخاب کنید.

این گزینه پیکربندی پیش‌فرض را در صورت نیاز آماده می‌کند، گواهی را در صورت نیاز می‌سازد و فعال می‌کند، MITM را روشن می‌کند و شروع خودکار بعد از راه‌اندازی مجدد را فعال می‌کند. پیکربندی و گواهی معتبر موجود را حفظ می‌کند و PassWall2 را نصب نمی‌کند.

### ۲. دانلود و اعتماد به گواهی عمومی

در **Basic → Setup** گزینه **Download public certificate** را انتخاب کنید. فقط `mycert.crt` را روی دستگاه‌هایی نصب کنید که باید از MITM استفاده کنند؛ کلید خصوصی روی روتر باقی می‌ماند.

- **macOS:** گواهی را باز کنید، به Keychain Access اضافه کنید و **Always Trust** را فعال کنید.
- **Windows:** گواهی را باز کنید، **Install Certificate** را بزنید و آن را در **Trusted Root Certification Authorities** قرار دهید.
- **Android:** تنظیمات Security را باز کنید، **Install a certificate** را انتخاب کنید و آن را به‌عنوان CA certificate نصب کنید.

نام منوها ممکن است در نسخه‌های مختلف سیستم‌عامل فرق کند. Firefox ممکن است از مخزن گواهی جداگانه استفاده کند. بعضی برنامه‌های native به گواهی نصب‌شده توسط کاربر اعتماد نمی‌کنند یا certificate pinning دارند؛ ابتدا مرورگر را آزمایش کنید.

### ۳. تنظیم مسیریابی پیشنهادی

اگر به مسیریابی PassWall2 نیاز ندارید، این مرحله را رد کنید. در غیر این صورت به **Basic → Routing** بروید و این موارد را انتخاب کنید:

- **Main routing profile** — پروفایل shunt که در PassWall2 فعال است.
- **Working VPN connection** — یک VPN موجود که از قبل کار می‌کند.

گزینه **Use recommended choices** را بزنید، سپس با **Preview selected routing** مقصدها را بررسی کنید و **Apply selected routing** را انتخاب کنید. مقصدهای MITM به سرویس روشن نیاز دارند؛ در صورت نیاز آن را از **Advanced → Service** روشن کنید. دستیار preview را بررسی و قوانین نامرتبط PassWall2 را حفظ می‌کند.

### ۴. بررسی عملکرد

به **Basic → Status** بروید و **Run check** را انتخاب کنید. این بررسی سرویس MITM روی روتر را آزمایش می‌کند و ثابت نمی‌کند که همه کلاینت‌ها به `mycert.crt` اعتماد دارند.

بعد از موفقیت، وب‌سایت‌ها را با مرورگر کلاینت آزمایش کنید. سایت MITM باید `MITM-DomainFronting` را به‌عنوان issuer نشان دهد؛ سایت VPN یا direct باید مرجع گواهی عمومی عادی خود را نشان دهد.

## مسیریابی پیشنهادی

مدل پیش‌فرض بر اساس هدف ترافیک است:

| ترافیک | مقصد | هدف |
| --- | --- | --- |
| Google Drive، ویدئوی YouTube و وب/سیگنالینگ Meet | MITM | استفاده از سرویس MITM محلی فقط برای دامنه‌های صریح Drive، `googlevideo.com` و میزبان‌های وب/سیگنالینگ Meet؛ رسانه صوتی/تصویری Meet باید روی هر دستگاه جداگانه آزمایش شود. |
| اپلیکیشن و API جمنای | VPN انتخاب‌شده | عبور ترافیک Gemini از VPN سالم. |
| وب‌سایت‌ها و IPهای ایران | Direct | عبور مستقیم ترافیک محلی انتخاب‌شده بدون VPN و MITM. |

گروه‌های اختیاری در **Basic → Routing** قرار دارند:

- **VPN Overrides** می‌تواند Gemini، بررسی اتصال Android، ورود و کنترل‌های YouTube، Google Play و سرویس‌های Android و ورود به حساب Google را شامل شود. `googlevideo.com` عمداً خارج است تا تحویل ویدئوی YouTube بتواند از MITM استفاده کند.
- **MITM-Compatible Services** می‌تواند دامنه‌های صریح Google Drive، ویدئوی YouTube، وب/سیگنالینگ Google Meet، وب‌سایت‌های Meta و سایت‌های مبتنی بر Fastly را شامل شود. گروه‌های Google همه سرویس‌های Google را route نمی‌کنند؛ رسانه صوتی/تصویری Meet ممکن است از UDP یا IPهای جداگانه استفاده کند، بنابراین قبل از اتکا به MITM یک تماس واقعی را روی هر دستگاه آزمایش کنید. Google Play و سرویس‌های Android در **VPN Overrides** باقی می‌مانند.
- **Regional Direct Access** از گروه‌های دامنه و IP ایران استفاده می‌کند.

هر checkbox یک گروه سرویس را داخل یکی از این انتساب‌ها فعال می‌کند و قانون جداگانه نمی‌سازد. بیشتر کاربران می‌توانند انتخاب‌های پیشنهادی را بدون تغییر نگه دارند.

## به‌روزرسانی

همان دستور نصب را دوباره اجرا کنید. به‌روزرسانی تنظیمات، گواهی فعال، وضعیت سرویس و مسیریابی PassWall2 را حفظ می‌کند. سپس LuCI را reload کنید و کارت‌های وضعیت را ببینید؛ تا وقتی LuCI درخواست نکرده گواهی جدید نسازید یا راه‌اندازی اولیه را تکرار نکنید.

## مشکلات رایج

- **PassWall2 شناسایی نمی‌شود:** MITM می‌تواند اجرا شود، اما مسیریابی خودکار به PassWall2 نیاز دارد. آن را نصب و فعال کنید و LuCI را reload کنید.
- **VPN یا پروفایل مسیریابی پیدا نشد:** یک VPN یا پروفایل shunt سالم در PassWall2 بسازید و به **Basic → Routing** برگردید.
- **مسیرهای MITM کار نمی‌کنند:** در **Advanced → Service** روشن بودن MITM و اعتماد کلاینت به `mycert.crt` را بررسی کنید.
- **خطای certificate:** فقط `mycert.crt` فعلی را نصب کنید و هرگز `mycert.key` را کپی نکنید؛ وضعیت گواهی را در **Advanced → Certificates** بررسی کنید.
- **برنامه native کار نمی‌کند:** بعضی برنامه‌ها CA کاربر را نمی‌پذیرند، certificate pinning دارند یا خارج از گروه انتخاب‌شده کار می‌کنند. ابتدا مرورگر را بررسی کنید.

## بخش Advanced

بیشتر کاربران به مرجع فنی نیاز ندارند. جزئیات چرخه گواهی، کنترل دستی سرویس، مسیریابی سفارشی، rollback، recovery، SOCKS محلی و فرمان‌های CLI در این فایل‌هاست:

- [راهنمای پیشرفته](docs/ADVANCED.md)
- [امنیت](SECURITY.md)
- [عملیات feed امضاشده](docs/SIGNED_FEED.md)
- [آزمایش انتشار](docs/RELEASE_TESTING.md)
- [روند مشارکت و توسعه](CONTRIBUTING.md)

## حذف

اگر مسیریابی اعمال شده است، ابتدا آن را از LuCI rollback کنید. سپس روی روتر:

**ROUTER:**

```sh
/etc/init.d/xray-mitm stop
/etc/init.d/xray-mitm disable
apk del luci-app-xray-mitm xray-mitm
```

بعد از پایان استفاده، `mycert.crt` را از trust store کلاینت‌ها حذف کنید. نسخه‌های پشتیبان و `mycert.key` همچنان محرمانه هستند.

## انتساب

پیکربندی domain-fronting بسته از [patterniha/MITM-DomainFronting v23](https://github.com/patterniha/MITM-DomainFronting/tree/v23) گرفته شده و تحت مجوز GPL-3.0 است. Xray-core، OpenWrt، LuCI و PassWall2 پروژه‌های upstream جداگانه هستند. به [اعلان‌های third-party](THIRD_PARTY_NOTICES.md) مراجعه کنید.
