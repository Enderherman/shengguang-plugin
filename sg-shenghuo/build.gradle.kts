// SG-Shenghuo：生存一区「共建桃花源」和「农夫厨房」。玩家交材料一截一截盖起主城新建筑，盖好就开放新玩法。
version = "1.7.1"

repositories {
}

sourceSets.main { java.srcDirs("../shared/yaml/src", "../shared/look/src", "../shared/look/src") }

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
