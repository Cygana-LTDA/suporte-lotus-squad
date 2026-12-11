"""Aplica a marca da Lotus sobre o codigo do Aspia.

Uso: python marca/aplicar.py <pasta-do-aspia>

Cada troca diz exatamente o texto que espera achar e quantas vezes. Se o Aspia mudar um
desses trechos numa versao nova, o programa para e mostra qual: nunca sai uma versao pela metade.
"""
import json
import re
import shutil
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

AQUI = Path(__file__).resolve().parent
MARCA = json.loads((AQUI / "marca.json").read_text(encoding="utf-8"))
CHAVE = (AQUI / "chave-publica-do-servidor.txt").read_text(encoding="ascii").strip()
NOME, EMPRESA = MARCA["nome"], MARCA["empresa"]
RGB = ", ".join("0x" + MARCA["cor"][i:i + 2] for i in (0, 2, 4))

erros, textos, mudados = [], {}, set()


def ler(caminho):
    if caminho not in textos:
        bruto = (ASPIA / caminho).read_bytes()
        textos[caminho] = [bruto.decode("utf-8").replace("\r\n", "\n"), b"\r\n" in bruto]
    return textos[caminho][0]


def gravar(caminho, novo):
    textos[caminho][0] = novo
    mudados.add(caminho)


def troca(caminho, antes, depois, vezes=1):
    try:
        texto = ler(caminho)
    except FileNotFoundError:
        erros.append(f"{caminho}: o arquivo nao existe mais")
        return
    achou = texto.count(antes)
    if achou != vezes:
        erros.append(f"{caminho}: esperava {vezes}x, achei {achou}x: {antes.strip()[:90]!r}")
        return
    gravar(caminho, texto.replace(antes, depois))


def textos_da_marca(texto):
    """Nome do programa nos textos que o cliente ve."""
    for antes, depois in (("Aspia Quick Support", NOME), ("Aspia Host", NOME), ("Aspia Chat", NOME),
                          ("Aspia", NOME)):
        texto = texto.replace(antes, depois)
    return texto


def nomes():
    for trecho, vezes in (('tr("Aspia Host")', 3), ('tr("Aspia Quick Support")', 3),
                          ('"If you exit from Aspia, it will', 1), ('the computer or Aspia again', 1),
                          ('"Aspia Host will be removed', 1)):
        troca("source/host/ui/host_window.cc", trecho, textos_da_marca(trecho), vezes)
    troca("source/host/ui/host_window.ui", "<string>Aspia Host</string>", f"<string>{NOME}</string>")
    troca("source/host/ui/host_window.ui", '<string notr="true">Aspia</string>',
          f'<string notr="true">{EMPRESA}</string>')
    troca("source/host/ui/notifier_window.cc", 'tr("Aspia Host")', f'tr("{NOME}")')
    troca("source/host/settings_util.cc", 'tr("Aspia")', f'tr("{NOME}")')
    troca("source/common/desktop/chat_widget.ui", "<string>Aspia Chat</string>", f"<string>{NOME}</string>")

    # As traducoes usam o texto original como chave: troca a chave e a traducao juntas.
    telas = {"HostWindow", "NotifierWindow", "SettingsUtil", "ChatWidget"}

    def tela(m):
        bloco = m.group(0)
        if re.search(r"<name>(.*?)</name>", bloco).group(1) not in telas:
            return bloco
        return re.sub(r"(<(source|translation)\b[^>]*>)(.*?)(</\2>)",
                      lambda t: t.group(1) + textos_da_marca(t.group(3)) + t.group(4), bloco, flags=re.S)

    for arquivo in sorted((ASPIA / "source/translations").glob("*.ts")):
        caminho = arquivo.relative_to(ASPIA).as_posix()
        antes = ler(caminho)
        depois = re.sub(r"<context>.*?</context>", tela, antes, flags=re.S)
        if depois == antes:
            erros.append(f"{caminho}: nenhuma traducao com o nome foi achada")
        gravar(caminho, depois)

    # Windows: propriedades do arquivo (aparecem no pedido de administrador e no gerenciador de tarefas).
    # O LegalCopyright do autor do Aspia fica: a licenca GPL manda manter.
    troca("source/version.rc", '"CompanyName",      "Dmitry Chapyshev"', f'"CompanyName",      "{EMPRESA}"')
    troca("source/version.rc", '"ProductName",      "Aspia"', f'"ProductName",      "{NOME}"')
    troca("source/host/host.rc", '"Aspia Host"', f'"{NOME}"')
    troca("source/host/credentials/resources.rc", '"Aspia Credentials"', f'"{NOME} (login)"')
    troca("source/host/credentials/credential.cc", 'L"Aspia"', f'L"{EMPRESA}"')
    troca("source/host/credentials/provider.cc", 'L"Aspia"', f'L"{EMPRESA}"')
    troca("source/host/service.cc", '"Aspia Host Service";', f'"{NOME}";')
    troca("source/host/service.cc", '"Accepts incoming remote desktop connections to this computer."',
          f'"Recebe o atendimento remoto da {EMPRESA} neste computador."')

    # Sobre: aviso de versao modificada (exigido pela GPL).
    codigo = MARCA["codigo_fonte"]
    link = f"<br><a href='{codigo}'>{codigo}</a>" if codigo else ""
    troca("source/common/desktop/about_dialog.cc", '    html += "<p>" + license + "</p>";\n',
          f'    html += "<p><b>{NOME}</b><br>Vers&atilde;o modificada pela {EMPRESA}, baseada no Aspia, de '
          f'Dmitry Chapyshev.{link}</p>";\n    html += "<p>" + license + "</p>";\n')


def visual():
    troca("source/common/resources/common.qrc", "        <file>aspia.ico</file>\n",
          "        <file>lotus.png</file>\n        <file>aspia.ico</file>\n")

    # Faixa com o logo no alto da janela.
    cabecalho = f'''    <item>
     <widget class="QFrame" name="lotus_cabecalho">
      <property name="styleSheet">
       <string notr="true">QFrame#lotus_cabecalho {{ background-color: #{MARCA["fundo"]}; border: 0; border-bottom: 3px solid #{MARCA["cor"]}; }}</string>
      </property>
      <layout class="QHBoxLayout" name="lotus_linha">
       <property name="spacing">
        <number>12</number>
       </property>
       <property name="leftMargin">
        <number>14</number>
       </property>
       <property name="topMargin">
        <number>10</number>
       </property>
       <property name="rightMargin">
        <number>14</number>
       </property>
       <property name="bottomMargin">
        <number>10</number>
       </property>
       <item>
        <widget class="QLabel" name="lotus_logo">
         <property name="minimumSize">
          <size>
           <width>40</width>
           <height>40</height>
          </size>
         </property>
         <property name="maximumSize">
          <size>
           <width>40</width>
           <height>40</height>
          </size>
         </property>
         <property name="pixmap">
          <pixmap resource="../../common/resources/common.qrc">:/img/lotus.png</pixmap>
         </property>
         <property name="scaledContents">
          <bool>true</bool>
         </property>
        </widget>
       </item>
       <item>
        <widget class="QLabel" name="lotus_nome">
         <property name="styleSheet">
          <string notr="true">QLabel {{ color: #ffffff; font: bold 15px; }}</string>
         </property>
         <property name="text">
          <string notr="true">{NOME}</string>
         </property>
        </widget>
       </item>
       <item>
        <spacer name="lotus_espaco">
         <property name="orientation">
          <enum>Qt::Orientation::Horizontal</enum>
         </property>
         <property name="sizeHint" stdset="0">
          <size>
           <width>0</width>
           <height>0</height>
          </size>
         </property>
        </spacer>
       </item>
      </layout>
     </widget>
    </item>
'''
    inicio = '    <item>\n     <layout class="QVBoxLayout" name="verticalLayout">\n'
    troca("source/host/ui/host_window.ui", inicio, cabecalho + inicio)

    # Vermelho da Lotus nos destaques (selecao, caixas marcadas, links), no tema claro e no escuro.
    fim = "    emit sig_themeChanged();\n}\n"
    troca("source/base/gui_application.cc", fim, f'''    QPalette lotus_palette = palette();
    lotus_palette.setColor(QPalette::Highlight, QColor({RGB}));
    lotus_palette.setColor(QPalette::HighlightedText, QColor(Qt::white));
    lotus_palette.setColor(QPalette::Accent, QColor({RGB}));
    setPalette(lotus_palette);

''' + fim)


def configuracao():
    """O programa ja sai apontado para o nosso servidor e pedindo o aceite do cliente."""
    db = "source/host/database.cc"
    linhas = "\n".join(f'    "{CHAVE[i:i + 80]}"' for i in range(0, len(CHAVE), 80))
    troca(db, "bool Database::isRouterEnabled() const\n{\n    return readSetting(kSettingRouterEnabled).toInt() != 0;\n",
          "bool Database::isRouterEnabled() const\n{\n"
          "    const QString value = readSetting(kSettingRouterEnabled);\n"
          "    return value.isEmpty() || value.toInt() != 0; // Lotus: ligado de fabrica.\n")
    troca(db, "    return Address::fromString(readSetting(kSettingRouterAddress), kDefaultRouterHostTcpPort);\n",
          "    QString address = readSetting(kSettingRouterAddress);\n"
          "    if (address.isEmpty())\n"
          f"        address = \"{MARCA['servidor']}\"; // Lotus: nosso servidor de fabrica.\n"
          "    return Address::fromString(address, kDefaultRouterHostTcpPort);\n")
    troca(db, "    return QByteArray::fromHex(readSetting(kSettingRouterPublicKey).toLatin1());\n",
          "    // Lotus: chave publica do nosso servidor de fabrica.\n"
          f"    static const char kLotusRouterPublicKey[] =\n{linhas};\n\n"
          "    QByteArray key = readSetting(kSettingRouterPublicKey).toLatin1();\n"
          "    if (key.isEmpty())\n"
          "        key = kLotusRouterPublicKey;\n"
          "    return QByteArray::fromHex(key);\n")
    troca(db, "    return readSetting(kSettingConnectConfirmation).toInt() != 0;\n",
          "    const QString value = readSetting(kSettingConnectConfirmation);\n"
          "    return value.isEmpty() || value.toInt() != 0; // Lotus: pede o aceite de fabrica.\n")
    troca(db, "    if (!ok)\n        return NoUserAction::ACCEPT;\n",
          "    if (!ok)\n        return NoUserAction::REJECT; // Lotus: sem ninguem no PC, nao entra.\n")

    # No Aspia, ver as informacoes do sistema nao pede aceite. Na nossa versao, tudo pede.
    troca("source/host/user_session.cc", '''    if (request.session_type() == proto::peer::SESSION_TYPE_SYSTEM_INFO)
    {
        LOG(INFO) << "Accept: confirmation for system info session NOT required";
        emit sig_confirmationReply(request.id(), true);
        return;
    }

''', "")


def atualizacoes():
    """Piloto: nao aceita atualizacao de ninguem (a oficial apagaria a marca).

    Sem chave cadastrada, o programa recusa qualquer pacote. Quando o nosso servidor de
    atualizacoes existir, entra aqui a nossa chave publica.
    """
    troca("source/base/build_config.h", '"https://aspia.org/updates"', f'"{MARCA["atualizacoes"]}"')
    troca("source/base/build_config.h", "std::array<QByteArrayView, 1> kUpdatePublicKeys",
          "std::array<QByteArrayView, 0> kUpdatePublicKeys")
    caminho = "source/base/build_config.cc"
    novo, n = re.subn(r"const std::array<QByteArrayView, 1> kUpdatePublicKeys =\n\{\n.*?\n\};\n",
                      "const std::array<QByteArrayView, 0> kUpdatePublicKeys = {};\n", ler(caminho), flags=re.S)
    if n == 1:
        gravar(caminho, novo)
    else:
        erros.append(f"{caminho}: nao achei a chave de atualizacao")
    troca("source/host/system_settings.cc", "settings_.value(kUpdateAutoUpdate, true)",
          "settings_.value(kUpdateAutoUpdate, false)")


def instalador():
    wxs = "installer/windows/host.wxs"
    troca(wxs, '<?define ServiceDisplayName="Aspia Host Service"?>', f'<?define ServiceDisplayName="{NOME}"?>')
    troca(wxs, '"Accepts incoming remote desktop connections to this computer."',
          f'"Recebe o atendimento remoto da {EMPRESA} neste computador."')
    troca(wxs, '<Directory Id="ApplicationMenuFolder" Name="Aspia" />',
          f'<Directory Id="ApplicationMenuFolder" Name="{EMPRESA}" />')
    # Deixa instalar um piloto por cima do outro sem desinstalar.
    troca(wxs, 'AllowSameVersionUpgrades="no"', 'AllowSameVersionUpgrades="yes"')
    troca("installer/windows/version.wxi", 'Manufacturer="Dmitry Chapyshev"', f'Manufacturer="{EMPRESA}"')
    for idioma in ("pt-br", "en-us"):
        troca(f"installer/windows/translations/host.{idioma}.wxl", ">Aspia Host<", f">{NOME}<")


def main():
    for etapa in (nomes, visual, configuracao, atualizacoes, instalador):
        etapa()
    if erros:
        print("NAO apliquei nada. O Aspia mudou nestes pontos:")
        for e in erros:
            print("  -", e)
        return 1
    for caminho in mudados:
        texto, crlf = textos[caminho]
        if caminho.endswith((".ui", ".ts", ".wxs", ".wxl", ".qrc", ".wxi")):
            ET.fromstring(re.sub(r"<!DOCTYPE[^>]*>", "", texto).encode("utf-8"))  # ainda e XML valido?
        (ASPIA / caminho).write_bytes((texto.replace("\n", "\r\n") if crlf else texto).encode("utf-8"))
    copiados = 0
    for origem in (AQUI / "arquivos").rglob("*"):
        if origem.is_file():
            shutil.copyfile(origem, ASPIA / origem.relative_to(AQUI / "arquivos"))
            copiados += 1
    print(f"Marca aplicada: {len(mudados)} arquivos alterados, {copiados} imagens trocadas.")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    ASPIA = Path(sys.argv[1]).resolve()
    sys.exit(main())
