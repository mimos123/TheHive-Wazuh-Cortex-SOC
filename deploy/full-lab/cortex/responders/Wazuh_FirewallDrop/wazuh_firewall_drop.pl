#!/usr/bin/perl
# Cortex responder (process runner): block an IP observable on the Wazuh agent that
# reported it, with Wazuh 4.x's firewall-drop active response.
#   1. POST /security/user/authenticate      -> JWT token
#   2. PUT  /active-response?agents_list=ID  -> {"command":"!firewall-drop", "alert":{"data":{"srcip":IP}}}
# The agent id comes from the observable tag "wazuh-agent:NNN" set by the Wazuh->TheHive
# integration. Cortex passes the job directory; input/output follow the Cortex protocol.
use strict;
use warnings;
use JSON::PP;

my $job = $ARGV[0] // '/job';
my $json = JSON::PP->new->utf8->canonical;

sub finish {
    my ($result) = @_;
    mkdir "$job/output";
    open(my $out, '>', "$job/output/output.json") or die "output: $!";
    print $out $json->encode($result);
    close $out;
    exit 0;
}
sub fail { finish({success => JSON::PP::false, errorMessage => $_[0]}) }

open(my $in, '<', "$job/input/input.json") or fail("Cannot read the job input");
my $input = $json->decode(do { local $/; <$in> });
close $in;

my $config   = $input->{config} // {};
my $artifact = $input->{data} // {};
my $ip       = $artifact->{data} // '';
fail('The observable must be an IP address') unless ($artifact->{dataType} // '') eq 'ip'
    && $ip =~ /^\d{1,3}(\.\d{1,3}){3}$/;
my ($agent) = map { /^wazuh-agent:(\d+)$/ ? $1 : () } @{$artifact->{tags} // []};
fail('No "wazuh-agent:<id>" tag on the observable') unless defined $agent;
fail('The manager itself (agent 000) is not a target') if $agent eq '000';

my $url  = $config->{wazuh_api_url} // 'https://wazuh.manager:55000';
my $user = $config->{wazuh_api_user} // 'wazuh-wui';
my $pass = $config->{wazuh_api_password} // fail('wazuh_api_password is not set');

sub curl {
    my @args = @_;
    open(my $pipe, '-|', 'curl', '-sk', '--max-time', '30', @args) or fail("curl: $!");
    my $body = do { local $/; <$pipe> };
    close $pipe;
    return $body // '';
}

my $token = curl('-u', "$user:$pass", '-X', 'POST', "$url/security/user/authenticate?raw=true");
fail('Wazuh API authentication failed') unless $token =~ /^[\w-]+\.[\w-]+\.[\w-]+$/;

my $body = $json->encode({command => '!firewall-drop', arguments => [],
                          alert => {data => {srcip => $ip}}});
my $answer = curl('-X', 'PUT', '-H', "Authorization: Bearer $token", '-H', 'Content-Type: application/json',
                  '-d', $body, "$url/active-response?agents_list=$agent");
my $reply = eval { $json->decode($answer) } // fail("Unexpected Wazuh API answer: $answer");
my $done = $reply->{data}{total_affected_items} // 0;
fail('Wazuh refused the command: ' . ($reply->{message} // $answer)) unless $done == 1;

finish({
    success    => JSON::PP::true,
    full       => {message => "firewall-drop sent to Wazuh agent $agent for $ip", wazuh => $reply},
    operations => [{type => 'AddTagToArtifact', tag => 'wazuh:blocked'},
                   {type => 'AddTagToCase', tag => "contained:$ip"}],
});
