// SG-Jei：配合 JReiProxyServer，让 JEI 一进服就用服务器配方，不再先弹「服务器不向JEI提供配方」。
version = "1.0.0"

dependencies {
    compileOnly("io.netty:netty-transport:4.2.16.Final")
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
    archiveBaseName.set("SG-Jei")
}
