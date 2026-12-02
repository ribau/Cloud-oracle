param(
    [ValidateSet('Menu', 'Demo', 'Testes', 'Compilar')]
    [string]$Modo = 'Menu'
)
$ErrorActionPreference = 'Stop'
$projectDir = $PSScriptRoot

function Find-JdkBin {
    if ($env:JAVA_HOME -and (Test-Path -LiteralPath (Join-Path $env:JAVA_HOME 'bin\javac.exe'))) {
        return (Join-Path $env:JAVA_HOME 'bin')
    }
    $compiler = Get-Command javac.exe -ErrorAction SilentlyContinue
    if ($compiler) { return (Split-Path -Parent $compiler.Source) }
    $toolsDir = Join-Path (Split-Path -Parent $projectDir) '.tools'
    if (Test-Path -LiteralPath $toolsDir) {
        $localJdk = Get-ChildItem -LiteralPath $toolsDir -Directory -Filter 'jdk-*' |
            Where-Object { Test-Path -LiteralPath (Join-Path $_.FullName 'bin\javac.exe') } |
            Select-Object -First 1
        if ($localJdk) { return (Join-Path $localJdk.FullName 'bin') }
    }
    throw 'Instale um JDK 17 ou superior e configure JAVA_HOME ou javac no PATH. Consulte README.md.'
}

$jdkBin = Find-JdkBin
$java = Join-Path $jdkBin 'java.exe'
$javac = Join-Path $jdkBin 'javac.exe'
$jar = Join-Path $jdkBin 'jar.exe'
$classesDir = Join-Path $projectDir 'build\classes'
$testClassesDir = Join-Path $projectDir 'build\test-classes'
New-Item -ItemType Directory -Path $classesDir -Force | Out-Null
$mainSources = @(Get-ChildItem -LiteralPath (Join-Path $projectDir 'src\main\java') -Recurse -Filter '*.java' | ForEach-Object { $_.FullName })
& $javac --release 17 -encoding UTF-8 -Xlint:all -Werror -d $classesDir @mainSources
if ($LASTEXITCODE -ne 0) { throw 'Falha na compilacao. Verifique se o JDK e 17 ou superior.' }
$jarPath = Join-Path $projectDir 'build\cloud-oracle.jar'
& $jar --create --file $jarPath --main-class br.edu.cloudoracle.Main -C $classesDir .
if ($LASTEXITCODE -ne 0) { throw 'Falha ao empacotar o JAR.' }

switch ($Modo) {
    'Compilar' { Write-Host "JAR gerado: $jarPath" }
    'Demo' {
        & $java -jar $jarPath --demo
        if ($LASTEXITCODE -ne 0) { throw 'A demonstracao falhou.' }
    }
    'Menu' {
        & $java -jar $jarPath
        if ($LASTEXITCODE -ne 0) { throw 'A aplicacao falhou.' }
    }
    'Testes' {
        New-Item -ItemType Directory -Path $testClassesDir -Force | Out-Null
        $testSources = @(Get-ChildItem -LiteralPath (Join-Path $projectDir 'src\test\java') -Recurse -Filter '*.java' | ForEach-Object { $_.FullName })
        & $javac --release 17 -encoding UTF-8 -Xlint:all -Werror -cp $classesDir -d $testClassesDir @testSources
        if ($LASTEXITCODE -ne 0) { throw 'Falha na compilacao dos testes.' }
        & $java -cp "$classesDir;$testClassesDir" br.edu.cloudoracle.TestesCloudOracle
        if ($LASTEXITCODE -ne 0) { throw 'Os testes falharam.' }
    }
}
