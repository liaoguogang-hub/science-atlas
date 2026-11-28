"""项目登记表：把「仓库里有哪些 App、各自叫什么、版本号写在哪」集中在一处。

背景
----
这个仓库只放一个可发版的 Android 项目：

- ``science-atlas``  科学图鉴（地理 / 天文 / 物理 / 化学）

早期脚本把项目路径写死成 ``history-atlas``，加第二个项目时就得改一遍工具、再改一遍 CI。
本模块把「项目清单」抽出来，工具按清单工作——加新项目只改这一处。

每个项目登记项包含：

``key``       项目标识，同时也是 tag 的前缀（``v1.2.3`` → ``science-atlas-v1.2.3``）
``name``      中文名，用于 Release 标题与提示文案
``dir``       项目在仓库根下的目录名
``apk_prefix`` 产物文件名（不含版本号）前缀，如 ``ScienceAtlas``
``version_file`` 项目自己的 VERSION 文件路径（相对仓库根）
``changelog`` 项目自己的 CHANGELOG 路径（相对仓库根）
``data_dir``  该项目的源数据目录（相对仓库根）
"""

import io
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Project:
    """一个可发版项目的登记信息。"""

    def __init__(self, key, name, directory, apk_prefix, app_id,
                 version_file, changelog, data_dir=None):
        self.key = key
        self.name = name
        self.dir = directory
        self.apk_prefix = apk_prefix
        self.app_id = app_id
        self.version_file = version_file
        self.changelog = changelog
        self.data_dir = data_dir

    # ---- 路径 ----

    @property
    def root(self):
        return os.path.join(ROOT, self.dir) if self.dir else ROOT

    @property
    def build_gradle(self):
        return os.path.join(self.root, "app", "build.gradle.kts")

    @property
    def dist_dir(self):
        return os.path.join(self.root, "dist")

    # ---- 版本相关文件名 ----

    def tag(self, version):
        """该项目某版本对应的 git tag 名。

        带项目前缀是为了让项目自己的版本号互不干扰——
        否则将来再加项目时，v1.1.5 会抢同一个 tag。
        """
        return f"{self.key}-v{version}"

    def apk_name(self, version):
        return f"{self.apk_prefix}-v{version}.apk"

    def apk_path(self, version):
        return os.path.join(self.dist_dir, self.apk_name(version))

    def release_title(self, version):
        return f"{self.name} v{version}"


# 仓库里的项目清单。**加新项目只改这里。**
PROJECTS = [
    Project(
        key="science-atlas",
        name="科学图鉴",
        directory="",
        apk_prefix="ScienceAtlas",
        app_id="com.scienceatlas.app",
        version_file="VERSION",
        changelog="CHANGELOG.md",
        data_dir="data",
    ),
]


def tag_for(project, version):
    """给出该项目的实际 tag 名。"""
    return project.tag(version)


def all_tags(project, version):
    """该版本可能用到的所有 tag 名（历史兼容时不止一个）。"""
    return {tag_for(project, version)}


def get_project(key):
    for p in PROJECTS:
        if p.key == key:
            return p
    known = ", ".join(p.key for p in PROJECTS)
    raise KeyError(f"未知项目：{key}（已登记：{known}）")


def read_text(path):
    if not os.path.exists(path):
        return ""
    return io.open(path, encoding="utf-8").read()
