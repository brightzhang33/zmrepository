动画生成脚本：秋日树林跑步女孩

本项目提供一个简单的命令行脚本，调用第三方文本生成视频（Text-to-Video）模型，根据中文提示词生成一段“秋天树林中蜿蜒小路上，一位美女在跑步”的短片。

说明
- 默认通过 Replicate 平台调用文本生成视频模型（例如 HunyuanVideo 等）。
- 你可以自定义提示词、时长、输出文件名，以及使用不同的模型。
- 运行脚本会将生成的视频下载到 outputs/ 目录。

准备工作
1) 安装依赖
   - Python 3.9+ 环境
   - 创建虚拟环境并安装依赖：

     python3 -m venv .venv
     source .venv/bin/activate
     pip install -r requirements.txt

2) 配置 API Key
   - 使用 Replicate 作为示例，需要设置环境变量 REPLICATE_API_TOKEN：

     export REPLICATE_API_TOKEN=你的_replicate_api_token

   - 你也可以在项目根目录创建 .env 文件，并写入：

     REPLICATE_API_TOKEN=你的_replicate_api_token

3) 选择模型（可选）
   - 默认使用 tencent/hunyuan-video（示例，具体可根据你在 Replicate 上可用的模型调整）。
   - 你可以通过 --model 参数指定不同模型的 slug（例如："tencent/hunyuan-video" 或包含版本的完整标识）。

快速开始
- 直接使用默认中文提示词（已内置双语，有助于跨模型效果）：

  python generate_video.py

- 自定义提示词：

  python generate_video.py --prompt "一个美女在秋天的树林里沿着蜿蜒的小路慢跑，阳光穿过树梢，金色落叶飞舞，电影质感，高清真实，8秒，24fps"

- 指定模型与输出路径：

  python generate_video.py \
    --model tencent/hunyuan-video \
    --prompt "一个美女在秋天的树林里沿着蜿蜒的小路慢跑，金色落叶，阳光穿过树梢，电影感，高清" \
    --seconds 10 \
    --outfile outputs/autumn_runner.mp4

- 传入额外模型参数（多次使用 --extra 传 key=value，会并入模型输入）：

  python generate_video.py \
    --extra negative_prompt="nsfw, nude, low quality, watermark" \
    --extra aspect_ratio=16:9 \
    --extra seed=42

常见问题
- 生成速度：取决于模型与队列情况，脚本会轮询任务状态并在完成后下载视频。
- 模型兼容性：不同模型的输入字段可能有所不同。脚本最小化依赖，仅强制传入 prompt；如需更精准控制，请用 --extra 传递特定模型需要的参数（如 duration、fps、cfg_scale、remove_watermark 等）。
- 内容安全：默认附带基础 negative_prompt 用于降低低质与不当内容出现的概率；请自行确保生成内容合规。

项目结构
- generate_video.py   命令行脚本（核心逻辑）
- requirements.txt    依赖清单
- .gitignore          忽略文件配置
- outputs/            脚本运行后自动创建，保存生成视频

许可证
- 本项目仅提供调用示例与脚本骨架。视频生成由第三方服务完成，请遵守对应服务条款与本地法律法规。
