// SG-Lingdi：领地面板（Residence）和地皮面板（PlotSquared）
version = "1.5.1"

// 界面的专属外观，几个插件共用一份源码
sourceSets.main { java.srcDir("../shared/look/src") }

dependencies {
    compileOnly("com.intellectualsites.plotsquared:plotsquared-core:7.6.1") { isTransitive = false }
    compileOnly("com.google.inject:guice:7.0.0") { isTransitive = false }
    compileOnly("com.sk89q.worldedit:worldedit-core:7.3.15") { isTransitive = false }
    compileOnly(project(":stubs:residence"))
    compileOnly("com.github.MilkBowl:VaultAPI:${property("vaultApiVersion")}") { isTransitive = false }
    compileOnly("net.luckperms:api:${property("luckpermsVersion")}")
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
    archiveBaseName.set("SG-Lingdi")
}
