// 只使用服务端自带的 Netty，不打进插件。
version = "0.1.0"

dependencies {
    compileOnly("io.netty:netty-transport:4.2.16.Final")
    testImplementation("io.netty:netty-transport:4.2.16.Final")
}

tasks.processResources {
    val props = mapOf("version" to project.version, "apiVersion" to project.property("paperApiVersion"))
    inputs.properties(props)
    filesMatching("plugin.yml") { expand(props) }
}

tasks.jar {
    archiveBaseName.set("SG-Network")
}
