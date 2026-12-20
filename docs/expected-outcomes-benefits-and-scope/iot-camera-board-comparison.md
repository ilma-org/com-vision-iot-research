# IoT Camera Board Comparison

Candidate ESP32 camera boards for the parking lot recordings and the prototype. Draft, 2026-12-20. Revised the same day after an independent check of specs, prices and stock.

> Specs and prices come from retailer and vendor pages found by web search on 2026-12-20 (links at the end). The first tables use international listings in USD, before shipping and tax. Thai shop prices in baht are in their own section below. Rows marked "not verified" are from general knowledge, not from a page checked today. Confirm the exact listing before buying, because the same board name is sold with different memory and camera sensors.

## What this research needs from the board

| Need | Why |
|---|---|
| Stream about 480p at 5–10 fps over local Wi-Fi | Main capture path: the PC receives and saves the frames |
| Run without stopping for 18–24 hours | One continuous recording covering day and night |
| microSD slot | Backup copy if Wi-Fi drops |
| Usable image at night | Night-time is in the data, though no accuracy target is set |
| Enough memory and speed for a small model | Only needed for the on-device path, which is optional |

## Comparison

| | AI-Thinker ESP32-CAM | Seeed XIAO ESP32S3 Sense | Freenove ESP32-S3-WROOM CAM | LILYGO T-Camera S3 | Espressif ESP32-S3-EYE |
|---|---|---|---|---|---|
| **Chip** | ESP32 (dual-core, 240 MHz) | ESP32-S3 (dual-core, 240 MHz) | ESP32-S3 (dual-core, 240 MHz) | ESP32-S3 | ESP32-S3 |
| **PSRAM** | 4 MB | 8 MB | 8 MB | 8 MB | 8 MB |
| **Flash** | 4 MB | 8 MB | 16 MB (model FNK0085B) or 8 MB (FNK0085) | 16 MB | 8 MB |
| **Camera** | OV2640, 2 MP | OV3660 or OV5640 (OV2640 discontinued) | OV2640, OV3660 in some batches (not verified). Generic version sold with OV2640, OV3660 or OV5640 | OV2640, 2 MP | OV2640, 2 MP |
| **microSD slot** | Yes | Yes, up to 32 GB | Freenove: yes. Generic version: not confirmed from the Thai listings | No (none in LILYGO's spec table) | Yes |
| **USB for programming** | No, needs a USB-serial adapter or the ESP32-CAM-MB board | Yes, USB-C | Yes (not verified) | Yes, USB-C | Yes, Micro-USB |
| **Extras** | Flash LED | Microphone, external antenna included | Second USB port (not verified) | OLED display, PIR motion sensor, microphone | LCD display, microphone |
| **Price found** | about $6–9 | about $14–19 | about $20–39 depending on seller (not verified) | about $17 (not verified) | about $45–70 (not verified) |
| **Typical use** | Cheapest Wi-Fi camera; simple streaming and snapshots | Very small edge-AI camera; TinyML tutorials are built around it | General ESP32-S3 camera development with full pin headers | Motion-triggered camera with a local display | Espressif's reference board for on-device vision (ESP-WHO) |

## Fit with this research

| | ESP32-CAM | XIAO ESP32S3 Sense | Freenove S3 CAM | T-Camera S3 | ESP32-S3-EYE |
|---|---|---|---|---|---|
| **Stream 480p at 5–10 fps** | Yes. About 14 fps measured at 640×480 | Yes | Yes | Yes | Yes |
| **SD card backup** | Yes | Yes | Yes | No | Yes |
| **On-device model** | Weak. One TinyML classifier is reported at about 850 ms per 96×96 image | Better. The S3 has vector instructions for ML and a faster camera interface | Same chip as the XIAO | Same chip | Same chip, best official examples |
| **Cost for the project** | Lowest | Low | Medium | Low | High, and the LCD is not needed |
| **Overall** | Good low-cost backup; fine if inference stays on the PC | Good, with an external antenna, but costly in Thailand and runs hot when streaming | **Recommended** in its generic N16R8 form, which Thai shops stock | Not suitable without an SD slot | More than this project needs |

## Price and availability in Thailand

Prices in baht from Thai online shops, found by web search on 2026-12-20. Shipping is extra (about 40–100 baht where shown). Stock changes quickly, so check the product page before ordering.

### ESP32-CAM (AI-Thinker type, OV2640)

| Shop | Price (baht) | Notes |
|---|---|---|
| [Analogread](https://www.analogread.com/product/3002/esp32-cam-board-with-ov2640) | 240 | Board and camera only. Needs a separate USB programmer |
| [Mikroelec](https://www.mikroelec.com/product/2059/esp32-cam-ov2640-wifi-bluetooth-camera-board) | 260 | Out of stock when checked |
| [EC-Bot](https://www.ec-bot.com/product/209/esp32cam-ov2640-esp32-%E0%B8%81%E0%B8%A5%E0%B9%89%E0%B8%AD%E0%B8%87-ov2640) | 290 | Board and camera only, no USB programmer; 2 left when checked; shipping 50 |
| [McuCity](https://www.mcucity.com/product/3779/esp32-cam-board-with-ov2640download-module) | 300 | Includes the USB download module |
| [GenLogic](https://www.genlogic.co.th/product/816/) | 320 | Ready-to-use set with USB upload module; 10 left when checked |
| [Arduitronics](https://www.arduitronics.com/product/2670/esp32-cam-wifi-bluetooth-camera-module-development-board-esp32-with-camera-module-ov2640) | 340 | Out of stock when checked |
| [AppSoftTech](https://www.appsofttech.com/product/367/) | 360 | Normal price 390; 3 in stock; USB programmer not included |
| [RobotSiam](https://www.robotsiam.com/product/288/esp32-cam-board-with-ov2640-download-module) | 390 | Includes the download module; normal price 400; out of stock when checked |

Expect about 240–390 baht. Buy a set that includes the USB download module, because the board has no USB port of its own. The cheapest in-stock sets with the module were McuCity (300) and GenLogic (320).

### ESP32-S3 camera boards

| Board | Shop | Price (baht) | Notes |
|---|---|---|---|
| Generic ESP32-S3 CAM N16R8 (16 MB flash, 8 MB PSRAM), OV2640 | [OR Technology](https://www.ortech-online.com/product/2279/) | 420 | **Out of stock when checked.** Normal price 440; shipping 100 |
| Generic ESP32-S3 CAM N16R8, choice of camera | [ModuleMore](https://www.modulemore.com/en/product/2583/esp32-s3-camera-board-ov2640-ov5640) | 420–450 | OV2640 (420) and OV5640 (440) out of stock; **OV3660 (450) in stock**. Shipping 40 or 65 |
| Generic ESP32-S3 CAM N16R8, choice of camera | [OR Technology](https://www.ortech-online.com/product/2281/) | 420–460 | OV2640 (420) out of stock; **OV3660 (420) and OV5640 (460) in stock** |
| Seeed XIAO ESP32S3 Sense (with camera) | [ArtronShop](https://www.artronshop.co.th/product/825/) | 900 | VAT included; OV3660 camera; 15 in stock when checked |
| Seeed XIAO ESP32S3 Sense (with OV2640) | [SmartFarmDIY](https://www.smartfarmdiys.com/product/1601/) | 998 | Flash-sale price. The same shop lists a 590 baht version without the camera |
| Seeed XIAO ESP32S3 Sense (with camera) | [OR Technology](https://www.ortech-online.com/product/5610/) | 990 | Normal price 1,050; in stock; shipping 100 |
| Espressif ESP32-S3-EYE | Newegg Thailand (import) | about 3,470 | No Thai shop found |
| Freenove ESP32-S3-WROOM CAM | — | — | No Thai shop found; import only |
| LILYGO T-Camera S3 | — | — | Not searched in Thailand |

Stock was read from the shop pages on 2026-12-20.

Notes:

- One shop lists an "XIAO ESP32S3 Sense" at 570 baht. That is close to the price of the version without a camera, so confirm that the camera is included before buying at that price.
- The generic ESP32-S3 CAM N16R8 has the same module family, memory and layout as the Freenove board in the tables above. The Freenove board has a microSD slot on the back, but the Thai listings for the generic board do not state one. Ask the seller or check a photo of the back of the board before ordering.

### Shopee and Lazada

Shopee and Lazada product pages could not be searched directly. These prices come from the BigGo price-comparison site (pages headed December 2026), which lists marketplace offers. They were read from the page layout and could not be re-checked independently, so confirm the price and seller on the live listing.

| Board | Marketplace (seller) | Price (baht) | Notes |
|---|---|---|---|
| ESP32-CAM with USB serial (CH340) | Shopee (u-ma_service) | 295 | |
| ESP32-CAM, OV2640, with uploader | Shopee (AGEBKK) | 500 | |
| ESP32-CAM with programmer | Shopee (englabxk.th) | 156–499 | The 156 option is labelled as the Type-C programmer |
| ESP32-CAM, OV2640 | Shopee (AC HardKits) | 54–268 | Price range across options |
| ESP32-CAM "complete set" | Shopee (kprappcompile) | 62–205 | The 62 option is labelled as the upload board only |
| ESP32-CAM-MB with OV2640 | Shopee (tenstarrobot.th, ships from overseas) | 432–458 | |
| ESP32-CAM, OV2640 | Lazada (GusTron) | 93 | Unusually low; check what is included |
| ESP32-S3 CAM N16R8, OV2640/OV5640/OV3660 | Lazada | 467 | Seller not captured |
| ESP32-S3 CAM N16R8, OV5640 | Lazada | 575 | Seller not captured |
| ESP32-S3 camera board, OV2640 | Shopee or Lazada (not captured) | 450 | |
| XIAO ESP32S3 Sense, with camera | Shopee (OR Technology) | 1,238 | Same seller lists 990 on its own website |
| XIAO ESP32S3 Sense, with camera | Lazada (OR Technology) | 1,337 | |

What this shows:

- **ESP32-CAM:** marketplace listings span about 90–900 baht. The lowest figures in a price range usually belong to an accessory option (the upload board alone), not the full board with camera. A realistic price for a full set is about 200–300 baht, similar to the shops above.
- **ESP32-S3 CAM N16R8:** about 450–575 baht on the marketplaces, so slightly more than the 420–460 baht at OR Technology and ModuleMore.
- **XIAO ESP32S3 Sense:** 1,238–1,337 baht on the marketplaces, more than the 900–990 baht on the shops' own websites.
- Several marketplace sellers ship from overseas, which adds delivery time.

## Recommendation

**Use an ESP32-S3 board with 8 MB PSRAM and a microSD slot. In Thailand the best value is the generic ESP32-S3 CAM N16R8 at about 420–460 baht, provided the seller confirms it has a microSD slot.** It has the same chip and memory as the XIAO ESP32S3 Sense for about half the local price (900–1,000 baht) and has a USB port for programming.

- **Camera variant:** the OV2640 version was sold out at both shops when checked. Take the OV3660 version (420–450 baht, in stock). Avoid the OV5640 for a 24-hour run unless a dry run shows its temperature is acceptable, because that sensor is reported to run hot.
- **Why not the XIAO:** price, and documented heat when streaming (see point 3 below). Its real advantage is the included external antenna, which matters if Wi-Fi at the lot is weak. Its SD card support is limited to 32 GB.
- **Spare:** one ESP32-CAM set with the download module (300–320 baht) gives a spare and a "cheapest possible hardware" comparison point. Both boards together cost roughly 720–780 baht before shipping.

If the model will certainly run on the PC, the ESP32-CAM alone is enough.

## Things to know before committing

1. **The current models decide the on-device question more than the board does.**
   The frozen ResNet-18 used in the repo has about 11.7 million parameters. That is about 12 MB even with 8-bit weights, more than the 8 MB of PSRAM, and it would be far too slow per slot, so it is impractical on these boards. Only the handcrafted-feature classifier (a colour histogram plus gradient-orientation features on 64×64 crops), or a very small quantized CNN on small crops, is realistic on an ESP32. The handcrafted code would have to be ported from Python to C. The device must also classify every slot in view, so the time per frame grows with the number of slots. A sensible reading for the proposal: on-device inference is attempted only with the lightweight model, and offloading to the PC is the default.

2. **Night-time image quality is limited on all of these boards.**
   The stock cameras are small sensors with no infrared lighting, so night frames depend on the lighting at the lot. Record a short night test before the full session. (General knowledge; no measurement of ESP32 camera low-light quality was found.)

3. **Do a dry run before the real 18–24 hour recording.**
   Long continuous streaming is where these boards tend to fail: unstable power, weak Wi-Fi signal, and heat. Reported figures:

   - **XIAO ESP32S3 Sense:** Seeed's own wiki measures a 63.6 °C peak after one hour of streaming without a heatsink (53.5 °C with heatsinks), against a rated maximum of 65 °C. Forum users report higher temperatures and streams that could not run indefinitely.
   - **ESP32-CAM:** averaged about 71 °C internally while streaming at 640×480 in the arXiv benchmark. It is also prone to brownouts if not powered from a solid 5 V supply.
   - **OV5640 sensor:** forum reports of overheating with a purple haze over the image.
   - **Generic ESP32-S3 CAM N16R8:** no thermal data found, which means unknown, not good.

   Run the chosen board for a few hours at the planned settings first, with a good 5 V supply, a heatsink on the chip, and the SD backup switched on.

4. **The recording will not fit in the repo's disk budget.**
   At 480p, a JPEG frame is roughly 20–40 KB. A 24-hour recording is then:

   | Frame rate | Frames in 24 h | Approximate size |
   |---|---|---|
   | 5 fps | 432,000 | 9–17 GB |
   | 10 fps | 864,000 | 17–35 GB |

   The frame size is an estimate, and the upper figure is the safer one for planning; measure it on the first test clip. The repo currently limits `data/` to 0.5 GB and the dev machine has little free disk, so the raw recording needs an external drive or cloud storage, with only sampled frames or short clips kept in the project folder.

   For the SD backup, a 32 GB card may not hold 24 hours at 10 fps, and the XIAO supports cards only up to 32 GB. Either save the backup at a reduced rate (for example 1–2 fps) or use a 64 GB card if the board and firmware accept it. Test the card on the actual board.

## Sources

- [ESP32-CAM guide, JLCPCB](https://jlcpcb.com/blog/esp32-cam-guide)
- [ESP32-CAM, Waveshare](https://waveshare.com/esp32-cam.htm)
- [ESP32-CAM (AI-Thinker), atomic14](https://www.atomic14.com/esp32/boards/esp32-cam/)
- [A Benchmark Reference for ESP32-CAM Module, arXiv 2505.24081](https://arxiv.org/abs/2505.24081v1): streaming frame rate and temperature. The 850 ms inference figure is from Samanta, Saha and Ghosh, "A low-power low-cost system for disaster locations detection using ESP32 CAM and TinyML", COMSNETS 2025, as cited in that paper
- [XIAO ESP32S3 getting started, Seeed wiki](https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/): camera sensors, SD limit, temperature
- [XIAO ESP32S3 Sense, Seeed product page](https://www.seeedstudio.com/XIAO-ESP32S3-Sense-p-5639.html)
- [XIAO ESP32S3 overheating thread, Seeed forum](https://forum.seeedstudio.com/t/my-xiao-esp32s3-with-camera-attached-is-overheating/276523)
- [OV5640 overheating thread, Arduino forum](https://forum.arduino.cc/t/esp32-cam-with-ov5640-overheating-purple-haze-over-image-and-very-warm-board-camera/1216720)
- [Freenove FNK0085 SD card tutorial](https://docs.freenove.com/projects/fnk0085/en/latest/fnk0085/codes/C/28_Read_and_Write_the_SDcard.html)
- [LILYGO T-Camera S3 wiki](https://wiki.lilygo.cc/products/t-camera-series/t-camera-s3/)
- [ESP32-CAM vs ESP32-S3 comparison](https://pamfinds.pages.dev/compare/esp32-cam-vs-esp32-s3/)
- [XIAO ESP32S3 Sense, Make: Magazine](https://makezine.com/products/boards/seeed-xiao-esp32s3-sense)
- [XIAO ESP32S3 Sense, RobotShop](https://ca.robotshop.com/products/seeed-studio-xiao-esp32-s3-sense)
- [XIAO ESP32-S3 Sense, Ameridroid](https://ameridroid.com/products/xiao-esp32-s3-sense)
- [Freenove ESP32-S3-WROOM CAM, Newegg](https://www.newegg.com/freenove-fnk0085b/p/3D0-0057-000H0)
- [LILYGO T-Camera S3](https://lilygo.cc/products/t-camera-s3)
- [ESP32-S3-EYE getting started guide, Espressif](https://documentation.espressif.com/esp-who/master/docs/en/get-started/ESP32-S3-EYE_Getting_Started_Guide.md)
- [ESP32-S3-EYE, DigiKey](https://www.digikey.com/en/products/detail/espressif-systems/ESP32-S3-EYE/17887518)
- [ESP32-S3-EYE, TME](https://www.tme.com/mx/en/details/esp32-s3-eye/development-kits-for-data-transmission/espressif/)
- [Camera application FAQ, Espressif](https://docs.espressif.com/projects/esp-faq/en/latest/application-solution/camera-application.html)
- [ESP32 camera board comparison, Circuit Digest](https://circuitdigest.com/articles/esp32-camera-dev-board-comparison)
