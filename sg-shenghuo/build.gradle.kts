// SG-Shenghuo：生存一区「桃源生活」，远航商队、茶馆牌桌、桃源来客、小伙伴。四样互不影响，可以单独关。
version = "1.0.0"

repositories {
}

sourceSets.main { java.srcDirs("../shared/yaml/src", "../shared/look/src") }

dependencies {
    compileOnly("dev.aurelium:auraskills-api-bukkit:${property("auraSkillsApiVersion")}")
    compileOnly("com.github.MilkBowl:VaultAPI:${property("vaultApiVersion")}") { isTransitive = false }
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
    archiveBaseName.set("SG-Shenghuo")
}
