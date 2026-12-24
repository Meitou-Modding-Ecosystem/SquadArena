using System.Net;
using System.Net.Sockets;
using System.Text;

namespace SquadRating.Tests;

/// <summary>
/// The tool talks to Meitou over the engine's loopback control socket (<c>--control-port</c>, engine docs/agent-playtest.md "The control
/// channel"): one line per command, JSON replies carrying its id, broadcasts in between.
/// </summary>
public sealed class ControlChannelTests
{
    [Fact]
    public void A_reply_is_found_past_broadcasts_and_other_ids()
    {
        using var game = new FakeGame(id =>
        [
            "{\"event\":\"speed\",\"seq\":1,\"t\":0,\"data\":{}}",
            "{\"id\":\"setup\",\"ok\":true}",
            $"{{\"id\":{id},\"ok\":true,\"data\":{{\"screen\":\"world\"}}}}",
        ]);
        using var channel = new ControlChannel(game.Port);

        var data = channel.Send("state", TimeSpan.FromSeconds(5));

        Assert.Equal("world", data.GetProperty("screen").GetString());
        Assert.StartsWith("state", game.Received.Single().Split(' ', 2)[1]);
    }

    [Fact]
    public void An_error_reply_throws_with_the_game_s_message()
    {
        using var game = new FakeGame(id => [$"{{\"id\":{id},\"ok\":false,\"error\":\"no such save\"}}"]);
        using var channel = new ControlChannel(game.Port);

        var error = Assert.Throws<ChannelException>(() => channel.Send("quickload nowhere", TimeSpan.FromSeconds(5)));

        Assert.Contains("no such save", error.Message);
    }

    [Fact]
    public void Commands_share_one_connection()
    {
        using var game = new FakeGame(id => [$"{{\"id\":{id},\"ok\":true}}"]);
        using var channel = new ControlChannel(game.Port);

        channel.Send("speed 5", TimeSpan.FromSeconds(5));
        channel.Send("state", TimeSpan.FromSeconds(5));

        Assert.Equal(2, game.Received.Count);
        Assert.Equal(1, game.Connections);
    }

    [Fact]
    public void No_game_on_the_port_means_no_answer()
    {
        using var channel = new ControlChannel(ControlChannel.FreePort());

        Assert.False(channel.Answers());
    }

    [Fact]
    public void A_silent_game_times_out()
    {
        using var game = new FakeGame(_ => []);
        using var channel = new ControlChannel(game.Port);

        Assert.Throws<ChannelException>(() => channel.Send("state", TimeSpan.FromMilliseconds(300)));
    }

    [Fact]
    public void Reply_ids_are_numbers_only()
    {
        Assert.Equal(42, ControlChannel.ReplyId("{\"id\":42,\"ok\":true}"));
        Assert.Null(ControlChannel.ReplyId("{\"id\":\"42\",\"ok\":true}"));
        Assert.Null(ControlChannel.ReplyId("{\"event\":\"x\"}"));
        Assert.Null(ControlChannel.ReplyId("control   listening"));
    }

    /// <summary>
    /// A stand-in for the game's control socket: answers each command line with the lines <c>reply(id)</c> gives.
    /// </summary>
    sealed class FakeGame : IDisposable
    {
        /// <summary>
        /// The listener on a free loopback port.
        /// </summary>
        readonly TcpListener _listener = new(IPAddress.Loopback, 0);

        /// <summary>
        /// The reply lines for a command id.
        /// </summary>
        readonly Func<long, string[]> _reply;

        /// <summary>
        /// The command lines received, in order.
        /// </summary>
        public List<string> Received { get; } = [];

        /// <summary>
        /// Connections accepted.
        /// </summary>
        public int Connections { get; private set; }

        /// <summary>
        /// The port the stand-in listens on.
        /// </summary>
        public int Port => ((IPEndPoint)_listener.LocalEndpoint).Port;

        /// <summary>
        /// Starts listening and serving connections in the background.
        /// </summary>
        public FakeGame(Func<long, string[]> reply)
        {
            _reply = reply;
            _listener.Start();
            _ = Task.Run(Serve);
        }

        /// <summary>
        /// Accepts connections until stopped.
        /// </summary>
        async Task Serve()
        {
            try
            {
                while (true)
                {
                    var client = await _listener.AcceptTcpClientAsync();
                    Connections++;
                    _ = Task.Run(() => Answer(client));
                }
            }
            catch (Exception e) when (e is SocketException or ObjectDisposedException)
            {
            }
        }

        /// <summary>
        /// Answers each line of one connection.
        /// </summary>
        void Answer(TcpClient client)
        {
            using (client)
            {
                var stream = client.GetStream();
                using var reader = new StreamReader(stream, Encoding.UTF8);
                try
                {
                    while (reader.ReadLine() is { } line)
                    {
                        lock (Received) Received.Add(line);
                        long id = long.Parse(line.Split(' ', 2)[0]);
                        foreach (string r in _reply(id)) stream.Write(Encoding.UTF8.GetBytes(r + "\n"));
                    }
                }
                catch (IOException)
                {
                }
            }
        }

        /// <summary>
        /// Stops listening.
        /// </summary>
        public void Dispose() => _listener.Stop();
    }
}
