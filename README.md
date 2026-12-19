# Desafio - Simulação de ataque de brute force de senhas com Medusa e Kali Linux

## Introdução

Esse desafio foi uma atividade desenvolvida dentro do bootcamp **Santander - Cibersegurança do Zero a Prática**.  
Durante a atividade foi possível simular e observar o planejamento e realização de um ataque de brute force e conhecer as ferramentas e técnicas envolvidas.

## 1. Preparação do Ambiente

Para essa atividade foram criadas duas máquinas virtuais (VMs) usando o Oracle Virtual Box (v7.0).

Convidado|Sistema Operacional|Endereço IP
---------------|---------------------|-------------
Metasploitable 2|Linux (Ubuntu server)|192.168.56.3
Kali Linux|Linux (Kali Linux)|192.168.56.10

A instancia [Metasploitable 2](https://docs.rapid7.com/metasploit/metasploitable-2-exploitability-guide/) é uma versão do Ubuntu Server propositalmente vulnerável para ser usada em testes e demonstração de vulnerabilidades.  
É recomendado não expô-la a redes hostis, por esse motivo as duas VMs foram conectados em uma rede host only. O processo de configuração é o seguinte:  

**1. Menu arquivo -> Ferramentas -> Gerenciamento de Rede.**
![Acessar as opções de gerenciamento de rede no VirtualBox](./images/step1.png)

**2. Selecione a opção criar e habilite o servidor de DHCP.**
![Criar interface de rede](./images/step2.png)

**3. Na configuração de cada máquina selecione na seção de rede, no menu "Conectado a", selecione host-only.**![Seleção de interface](./images/step3.png)

## 2. Mapeando Serviços

Para entender qual o tamanho da superfície de ataque vamos utilizar o programa nmap para descobrir quais serviços estão sendo executados e suas versões, e em quais portas estão escutando. Usaremos o seguinte comando:

```shell
nmap -p- -sV -n 192.168.56.3s
```

Foram usados os parâmetros  

* -p-: Varre todas as portas do alvo.
* -sV: Testa as portas abertas na tentativa de determinar informações sobre serviços/versão
* -n:  ignora a resolução de DNS

![Resultado da varredura](./images/nmap_scan.png)
Observando o resultado podemos ver que existem diversos serviços expostos, mas em nossa atividade vamos focar em três deles em nossos ataques de força bruta. Os serviços de FTP, SMB, e o servidor web.

## 3. Ataque de força bruta

Um ataque de força bruta consiste em conseguir acesso a um sistema através de diversas tentativas de autenticação usando várias combinações de login e senha. Exitem diversas ferramentas que automatizam esse tipo de ataque, no nosso caso estaremos utilizando a ferramenta Medusa por permitir ataques à autenticação remota e processamento paralelo.  
Para realizar o ataque são necessárias duas listas uma contendo nomes de usuários e outra contendo senhas. Vamos usar o seguinte comando para gera-las:  

***Lista de usuários***

```shell
echo -e "user\nmsfadmin\nadmin\nroot" > wordlist_users.txt
```

***Lista de senhas***

```shell
echo -e "123456\npassword\nqwerty\nmsfadmin" > wordlist_pass.txt
```

### 3.1  Ataque ao serviço de FTP

Para iniciar um ataque ao serviço de FTP hospedado no Metasploitable vamos executar o seguinte comando:

```shell
medusa -h 192.168.5.3 -U wordlist_users.txt -P wordlist_pass.txt
```