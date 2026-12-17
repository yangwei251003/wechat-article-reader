# 来源与实际增量

上游：https://github.com/Bwkyd/wexin-read-mcp，原HEAD 955d3cc8031b8da66f912c1c29eb0aae1b901fb2，作者Bwkyd，MIT。原本机只修改src/server.py，并另有外部工具exe/zip及官方Windows安装脚本；不能把整个上游项目说成个人从零开发。

已有本地增量将简单字符串URL判断改为结构化主机/协议/文章路径验证。本轮在此基础上补充userinfo/端口拒绝、Windows CRLF处理及非映射frontmatter错误，并增加12项实际夹具回归与真实stdio MCP检查。

原二进制/zip不分发；上游响应截图涉及文章界面，未确认再分发内容边界，仅在历史文档中链接来源。PRD为上游设计资料，本地示例路径已泛化，不把设计目标当成已验证在线能力。
