# ComfyUI Krea 2 Turbo · 05 两段式 2K 放大重绘工作流合集

本仓库收录 **Krea 2 Turbo 05 系列工作流** 的当前最新版与历史演进版本，并将配套的全部 **13 个 LoRA + `4x-UltraSharp.pth` 放大模型（总计约 3.31 GiB）** 打包托管在本仓库的 [GitHub Release (`v1.0`)](https://github.com/kailongshu/comfyui-krea2-workflow-05/releases/tag/v1.0) 中，支持断点续传一键拉取。

---

## 一、工作流版本一览

| 版本 | 文件路径 | 节点数 | 第三方插件依赖 | 说明 |
| :--- | :--- | :---: | :--- | :--- |
| **v5（当前最新）** | `workflows/05_krea2_turbo_2k_B.json` | 50 | `rgthree-comfy` | 4 套固化画风预设三联动（LoRA 堆栈 + 开场词 + 输出前缀）、潜空间/像素超分双 2K 放大路线、可选参考图控制、画幅比例选择器 |
| **v1（截图经典版）** | `workflows/history/05_v1_classic_5lora_17nodes.json` | 17 | **无（100% 原生节点）** | 5 个 LoRA 串联 → 1152×768 8 步底图 → 2.00x `bislerp` 潜空间放大 → 2304×1536 (`denoise=0.45`) → 分块解码；**最推荐新手 / Intel Arc XPU 首跑验证** |
| **v2（7 LoRA 串联版）** | `workflows/history/05_v2_chain_7lora_19nodes.json` | 19 | **无（100% 原生节点）** | 调整为 7 个 LoRA 串联（移出 `V1` 和 `si_(wooupp)`） |
| **v3（堆栈精简版）** | `workflows/history/05_v3_rgthree_stack_13nodes.json` | 13 | `rgthree-comfy` | 改用 `Power Lora Loader (rgthree)` 单节点堆栈管理 7 个 LoRA，支持独立 Model/CLIP 强度开关 |
| **v4（堆栈 + 参考图版）** | `workflows/history/05_v4_stack_with_ref_16nodes.json` | 16 | `rgthree-comfy` | 在 v3 基础上接入 `ReferenceLatent` 参考图链路并新增 `amber-dusk-anime-comfy` |

> **说明**：所有工作流中使用的 `ResolutionSelector`、`VAEDecodeTiled`、`ReferenceLatent` 等均为新版 ComfyUI 官方内置节点（要求 ComfyUI 版本支持 `krea2`，实测基于 ComfyUI `0.47.4`）；第三方插件仅 v3/v4/v5 需要纯 Python/前端插件 [`rgthree-comfy`](https://github.com/rgthree/rgthree-comfy)，**全程无任何 CUDA 编译依赖插件**。

---

## 二、基础大模型（需从官方源单独下载）

三个基础模型体积较大，请直接从 Hugging Face / ModelScope 官方仓库拉取：

| 类别 | 文件名 | 大小 | 存放目录 | 官方来源 |
| :--- | :--- | :---: | :--- | :--- |
| 主模型 (UNET) | `krea2_turbo_fp8_scaled.safetensors` | ~12.24 GiB | `models/diffusion_models/` | `Comfy-Org/Krea-2` (`diffusion_models/krea2_turbo_fp8_scaled.safetensors`) |
| 文本编码器 (CLIP) | `qwen3vl_4b_fp8_scaled.safetensors` | ~4.88 GiB | `models/text_encoders/` | `Comfy-Org/Krea-2`（`CLIPLoader` 类型选 `krea2`） |
| VAE | `qwen_image_vae.safetensors` | ~242 MiB | `models/vae/` | `Comfy-Org/Krea-2` / `Qwen-Image` |

---

## 三、一键下载全部 LoRA 与放大模型（自动校验 SHA-256）

仓库自带零依赖 Python 3 断点续传脚本 `scripts/download_assets.py`，会自动从 [Release `v1.0`](https://github.com/kailongshu/comfyui-krea2-workflow-05/releases/tag/v1.0) 下载到正确子目录并还原原始文件名：

```bash
# 下载全部 13 个 LoRA + 4x-UltraSharp.pth（约 3.31 GiB）
python scripts/download_assets.py --models-dir "你的ComfyUI路径/models"

# 仅下载 v1 经典版所需的 5 个 LoRA（约 1.43 GiB）
python scripts/download_assets.py --models-dir "你的ComfyUI路径/models" --version v1

# 仅下载 v5 最新预设版所需的 12 个 LoRA + 4x-UltraSharp.pth（约 2.87 GiB）
python scripts/download_assets.py --models-dir "你的ComfyUI路径/models" --version v5
```

> **手动下载注意**：GitHub Release 会自动把文件名中的英文括号 `(` `)` 替换为点号 `.`，因此如果手动下载 `si_.wooupp._000001000.safetensors`，放入 `models/loras/` 后请务必改回原名 `si_(wooupp)_000001000.safetensors`（使用上面的下载脚本会自动处理，无需手动改名）。

---

## 四、Release `v1.0` 配套模型清单

| 目标目录 | 本地精确文件名 | 大小 | 适用版本 |
| :--- | :--- | :---: | :--- |
| `loras/` | `krea2_auroraNostalgia_AURORAL-1.1.safetensors` | 871.8 MiB | v1 ~ v5 |
| `loras/` | `light_krea2_loraholic.safetensors` | 13.7 MiB | v1 ~ v5 |
| `loras/` | `Detailer_-_Krea2_project.safetensors` | 109.0 MiB | v1 ~ v5 |
| `loras/` | `si_(wooupp)_000001000.safetensors` | 218.0 MiB | v1, v5 |
| `loras/` | `V1.safetensors` | 218.0 MiB | v1, v5 |
| `loras/` | `wlop_c1-st4000.safetensors` | 223.8 MiB | v2 ~ v5 |
| `loras/` | `Japanese-semi-realistic-anime-Krea2-v1.safetensors` | 218.0 MiB | v2 ~ v5 |
| `loras/` | `luminous-anime-film-comfy.safetensors` | 223.8 MiB | v2 ~ v5 |
| `loras/` | `skindetails_krea2_loraholic.safetensors` | 6.9 MiB | v2 ~ v5 |
| `loras/` | `amber-dusk-anime-comfy.safetensors` | 447.5 MiB | v4 |
| `loras/` | `krea2Darkrealism_v1_fp16_r32.safetensors` | 220.0 MiB | v5 |
| `loras/` | `luminous-nocturnal-bloom-comfy.safetensors` | 447.5 MiB | v5 |
| `loras/` | `Afterlight_v1.safetensors` | 109.0 MiB | v5 |
| `upscale_models/` | `4x-UltraSharp.pth` | 63.9 MiB | v5 |

---

## 五、不同显卡运行建议

- **NVIDIA 8GB+ 显存（实测 RTX 5060 Laptop 8G + 16G 内存）**：使用新版 ComfyUI（开启 DynamicVRAM），完整跑完两段 2K（`1152×768` → `2304×1536`）单张约 **3.5 分钟**。
- **Intel Arc B580 12GB（配 32GB 内存）**：
  - 必须开启主板 **ReBAR**，使用 **PyTorch 原生 XPU 后端**（不要装 CUDA 版，也不要用 DirectML）。
  - 启动设置 `SYCL_UR_USE_LEVEL_ZERO_V2=1` 并加 `--lowvram`（或 `--reserve-vram 3`）防止 Windows WDDM 显存倒灌。
  - 优先先用 `workflows/history/05_v1_classic_5lora_17nodes.json`（纯原生节点）验收；如 `fp8_scaled` 在当前 XPU 栈报 `float8_e4m3fn` 错误或黑图，可将主模型改用 Krea 2 Turbo 的 **GGUF (`Q6_K`/`Q5_K_M`)** 量化版，**切勿下载 `nvfp4`**。
