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

Um ataque de força bruta consiste em conseguir acesso a um sistema através de diversas tentativas de autenticação usando várias combinações de login e senha. Exitem diversas ferramentas que automatizam esse tipo de ataque, no nosso caso estaremos utilizando a ferramenta Medusa e a Hydra por permitir ataques à autenticação remota e processamento paralelo.  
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
medusa -h 192.168.5.3 -U wordlist_users.txt -P wordlist_pass.txt -M ftp -t 6
```

O resultado é esse:  

![Resultado do ataque](./images/attack_ftp.png)

O comando resultou em uma combinação de login e senha valido, o usuário "msfadmin" e a senha "msfadmin". Vamos fazer uma tentativa de acesso com as credencias que encontramos:

![Conexão via FTP](./images/ftp_connection.png)

A tentativa retornou o código 230 de login bem sucedido. Com isso obtemos o acesso ao servidor de FTP

### 3.2 Ataque a formulários de login web

Para a tentativa de ataque a um formuário web vamos acessar a página de exemplo hospedada na instancia do Metasploitable

192.168.56.3/dvwa/login.php

Precisamos também entender quais parametros são enviados na chamada da página. Vamos descobrir isso observando como a pagina se comporta durante uma tentativa de login. Abrindo as ferramentas de desenvolvimento do navegador e acessando a seção de rede vemos que durante o processo a pagina envia uma requisição contendo o parametros username, password e Login.
![Formulário de login](./images/login_form.png)

De posse dessas informações e usando as duas wordlists criadas no exemplo de ataque ao servidor de ftp, vamos iniciar o ataque a este formulario utilizando a Hydra.

O comando para o ataque é este:

```shell
hydra -L wordlist_users.txt -P wordlist_pass.txt 192.168.56.3 http-post-form "/dvwa/login.php:username=^USER^&password=^PASS^&Login=Login:Login Failed"
```

![Resultado do ataque com Hydra](./images/attack_http.png)
Agora vamos realizar uma tentativa de autenticação com as credenciais encontradas.
![Tentativa de login](./images/site_login.png)

### 3.3 Ataque ao serviço SMB

Nesse cenário vamos simular uma tentativa de acesso a um serviço SMB usando a técnica de password spraying, que consiste em testar um número reduzido de senhas em um número grande de usuários. Vamos enumerar os usuários usando o comando:  

```shell
enum4linux -U 192.168.56.3 | grep user: | tee smb_prelist.txt
```

![Lista de usuarios do SMB](./images/smb_userlist.png)

A partir dessas informações vamos criar a lista de usuários

```shell
echo -e "user\nmsfadmin\nservice" > users_smb.txt
```

E uma lista de senhas

```shell
echo -e "password\n123456\nwelcome123\n" > pass_smb.txt
```

E agora vamos realizar o ataque usando o comando

```shell
medusa -h 192.168.56.3 -U users_smb.txt -P pass_smb.txt -M smbnt -t 2 -T 50 | grep SUCCESS
```

![Invasão e login no servidor SMB](./images/attack_smb.png)

## 4. Mitigação

A adoção de senhas complexas e a configuração adequada dos serviços diminui a superfice de ataque. Essas medidas combinadas com 2FA, substituir as senhas utilizadas frequentemente são boas praticas que dificultam a vida do atacante.
