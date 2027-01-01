// SG-Sign：个人每日签到，数据存插件目录 data.yml，不连数据库，不依赖 sg-common
version = "1.0.3"

// 界面的专属外观，几个插件共用一份源码
sourceSets.main { java.srcDir("../shared/look/src") }

dependencies {
    compileOnly("com.github.MilkBowl:VaultAPI:${property("vaultApiVersion")}") {
        isTransitive = false
    }
    compileOnly("me.clip:placeholderapi:${property("placeholderApiVersion")}") {
        isTransitive = false
    }
}

tasks.processResources {
    val props = mapOf(
        "version" to project.version,
        "apiVersion" to project.property("paperApiVersion"),
    )
    inputs.properties(props)
    filesMatching("plugin.yml") { expand(props) }
}

tasks.jar {
    archiveBaseName.set("SG-Sign")
}
