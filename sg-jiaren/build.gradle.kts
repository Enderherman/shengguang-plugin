// SG-Jiaren：管 FakePresence 的假人进出，让每个名字的军衔固定
version = "1.0.1"

tasks.processResources {
    val props = mapOf(
        "version" to project.version,
        "apiVersion" to project.property("paperApiVersion"),
    )
    inputs.properties(props)
    filesMatching("plugin.yml") { expand(props) }
}

tasks.jar {
    archiveBaseName.set("SG-Jiaren")
}
