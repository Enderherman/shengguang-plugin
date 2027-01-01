// SG-Yinliang：按名字把某些原版声音调小（铁傀儡）。声音是服务器发给客户端的，发出前改音量，不动生物本身。
version = "1.0.0"

dependencies {
    compileOnly("io.netty:netty-transport:4.2.16.Final") { isTransitive = false }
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
    archiveBaseName.set("SG-Yinliang")
}
